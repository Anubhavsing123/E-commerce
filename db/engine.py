from sqlalchemy.ext.asyncio import  create_async_engine
import ssl
from db.config import (
    Host,
    password,
    username,
    port,
    db_name,
    ca_path
)
ssl_context = ssl.create_default_context(
    cafile=ca_path
)
DB_url=f"mysql+aiomysql://{username}:{password}@{Host}:{port}/{db_name}"
engine = create_async_engine(
    DB_url,
    connect_args={
        "ssl": ssl_context
    },
)