import asyncio
from sqlalchemy import select

from db.session import Session
from account.User.model import User
from account.Refresh_token.utils import create_tokens


async def main():

    async with Session() as session:

        # Get an actual user from database
        result = await session.scalars(
            select(User).where(User.email == "your_email@example.com")
        )

        user = result.first()

        if not user:
            print("User not found")
            return

        # Actual session + actual User
        token = await create_tokens(session, user)

        print("TOKEN:")
        print(token)

        print("\nKEYS:")
        print(token.keys())

        print("\nVALUES:")
        print(token.values())


asyncio.run(main())