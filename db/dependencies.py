from db.session  import Session
from collections.abc import   AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Annotated
from fastapi import Depends
from db.engine import engine
async def get_db()->AsyncGenerator[AsyncSession| None]:
  async  with Session() as session:
        print("=====appication start=========")
        yield session
        print("==========application close========")
SessionDep=Annotated[AsyncSession,Depends(get_db)]