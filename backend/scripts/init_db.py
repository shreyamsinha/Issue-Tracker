import asyncio

from app.core.db import Base, engine

# import all models so metadata is populated
from app.models import comment, issue, user  # noqa


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


if __name__ == "__main__":
    asyncio.run(init_db())
