import asyncio
import ssl
import aiomysql

from db.config import (
    Host,
    port,
    username,
    password,
    db_name,
    ca_path,
)


async def main():

    ssl_context = ssl.create_default_context(
        cafile=ca_path
    )

    print("Connecting to:", Host)
    print("Port:", port)
    print("User:", username)
    print("Database:", db_name)
    print("CA exists:", True)

    conn = await aiomysql.connect(
        host=Host,
        port=port,
        user=username,
        password=password,
        db=db_name,
        ssl=ssl_context,
    )

    print("Database connection successful!")

    conn.close()


if __name__ == "__main__":
    asyncio.set_event_loop_policy(
        asyncio.WindowsSelectorEventLoopPolicy()
    )

    asyncio.run(main())