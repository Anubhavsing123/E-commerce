# JWT + Refresh Token Flow — Explanation

This document explains what the `access_token()` and `create_tokens()` functions do,
how the JWT payload is built, and a bug found in the current implementation.

---

## 1. Overview

This module implements a standard **access token + refresh token** authentication
pattern:

- **Access token** — a short-lived, self-contained JWT that the client sends with
  every API request (e.g. `Authorization: Bearer <access_token>`).
- **Refresh token** — a long-lived, opaque random string stored in the database.
  When the access token expires, the client uses the refresh token to get a new
  access token without logging in again.

---

## 2. `access_token()` — building the JWT

```python
def access_token(data: dict, expire_date: timedelta = None):
    to_encode = data.copy()
    expire_date = datetime.now(timezone.utc) + (expire_date or timedelta(minutes=15))
    to_encode.update(data={"exp": expire_date})
    return jwt.encode(to_encode, JWT_SECERT_KEY, JWT_ALGO)
```

### Step by step

1. **`to_encode = data.copy()`**
   Copies the caller-supplied dictionary so the original `data` isn't mutated.
   This dictionary becomes the **JWT payload** (the claims inside the token).

2. **Expiry calculation**
   `expire_date` defaults to `None`, so if the caller doesn't pass one, the token
   expires **15 minutes** from now (`timedelta(minutes=15)`). If a custom
   `timedelta` is passed, that's used instead.

3. **`to_encode.update({"exp": expire_date})`**
   Adds the `exp` claim — a **registered JWT claim** that most JWT libraries
   (including `python-jose`, used here) automatically validate. If a token is
   decoded after this timestamp, verification will fail with an expired-signature
   error.

4. **`jwt.encode(...)`**
   Signs the payload using:
   - `JWT_SECERT_KEY` — your secret signing key (from env config)
   - `JWT_ALGO` — the signing algorithm (e.g. `HS256`)

   The result is a compact JWT string: `header.payload.signature`.

### What's in the payload?

In `create_tokens()`, the payload passed in is:

```python
data={"sub": str(user.id)}
```

- **`sub`** (subject) is a standard JWT claim meaning "who this token is about" —
  here, the user's ID (cast to `str`, since JWT claims should be JSON-safe and
  IDs are often UUIDs or ints that get serialized as strings).
- After `access_token()` runs, the actual encoded payload becomes:
  ```json
  {
    "sub": "123",
    "exp": 1732300000
  }
  ```

Anyone can **decode** (base64) a JWT payload and read it — it is *not encrypted*,
only *signed*. Never put secrets (passwords, raw tokens) in the payload. The
signature only proves the token wasn't tampered with and was issued by you.

---

## 3. `create_tokens()` — issuing both tokens

```python
async def create_tokens(session: AsyncSession, user: User):
    access_tokens = access_token(data={"sub": str(user.id)})
    refresh_token = secrets.token_urlsafe(16)
    expire_at = datetime.now(timezone.utc) + timedelta(days=int(JWT_REFRESH_TOKEN_TIME_DAY))
    refresh_token = Refresh_Token(
        user_id=user.id,
        token=refresh_token,
        expire_at=expire_at,
    )
    session.add(refresh_token)
    return {
        "access_token": access_tokens,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }
```

### Step by step

1. **Access token** is generated via `access_token()` as described above.

2. **Refresh token value**: `secrets.token_urlsafe(16)` generates a
   cryptographically secure, URL-safe random string (16 bytes → ~22 characters).
   This is **not a JWT** — it's an opaque random secret. That's intentional:
   refresh tokens are meant to be looked up and validated against the database
   (so they can be revoked), unlike access tokens which are self-verifying.

3. **`expire_at`**: computed using `JWT_REFRESH_TOKEN_TIME_DAY` (days), much
   longer-lived than the access token (minutes).

4. **`Refresh_Token(...)`**: an ORM model instance representing a row to insert
   into the refresh-token table, linked to the user via `user_id`.

5. **`session.add(refresh_token)`**: stages the new row for insertion.

6. **Return value**: a dict meant to be sent back to the client (typically as a
   JSON response), containing both tokens and the token type (`"bearer"` is the
   standard OAuth2 convention indicating how the access token should be sent).

### ⚠️ Bug: variable name collision

The variable `refresh_token` is reused for two different things:

```python
refresh_token = secrets.token_urlsafe(16)   # (1) a string
refresh_token = Refresh_Token(...)          # (2) now an ORM object
```

By the time the function returns:

```python
"refresh_token": refresh_token,   # this is the ORM OBJECT, not the string!
```

The API response will try to serialize a SQLAlchemy model instance instead of
the actual token string — this will either throw a serialization error or leak
internal object data, and the client will never receive a usable refresh token.

### ⚠️ Missing commit

`session.add(refresh_token)` only **stages** the object in the session; it does
not persist it to the database. Unless something else in the request lifecycle
calls `await session.commit()`, the refresh token row may never actually be
saved.

### Suggested fix

```python
async def create_tokens(session: AsyncSession, user: User):
    access_tokens = access_token(data={"sub": str(user.id)})

    refresh_token_str = secrets.token_urlsafe(16)
    expire_at = datetime.now(timezone.utc) + timedelta(
        days=int(JWT_REFRESH_TOKEN_TIME_DAY)
    )

    refresh_token_row = Refresh_Token(
        user_id=user.id,
        token=refresh_token_str,
        expire_at=expire_at,
    )
    session.add(refresh_token_row)
    await session.commit()

    return {
        "access_token": access_tokens,
        "refresh_token": refresh_token_str,
        "token_type": "bearer",
    }
```

Key changes:
- Separate variable names (`refresh_token_str` vs `refresh_token_row`) so nothing
  gets overwritten.
- `await session.commit()` so the refresh token is actually persisted.
- The response now returns the plain string the client needs to send back later
  to request a new access token.

---

## 4. Typical flow in an app

1. User logs in → `create_tokens()` is called → client receives
   `access_token` + `refresh_token`.
2. Client stores both (access token often in memory, refresh token in an
   HttpOnly cookie or secure storage) and sends the access token on each request.
3. Access token expires (e.g. after 15 min) → client calls a `/refresh` endpoint
   with the refresh token.
4. Server looks up the refresh token in the DB, checks `expire_at`, and if valid,
   issues a new access token (and optionally rotates the refresh token).
5. If the refresh token is missing/expired/revoked, the user must log in again.

---

## 5. Minor notes

- `print("============", type(access_tokens))` in the original code looks like
  leftover debug output — safe to remove in production.
- `JWT_ACCESS_TOKEN_TIME_MIN` is read from config but never actually used in
  `create_tokens()` — currently the 15-minute default inside `access_token()`
  always applies unless you explicitly pass `expire_date=timedelta(minutes=int(JWT_ACCESS_TOKEN_TIME_MIN))`.