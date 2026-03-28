import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from sqlalchemy import create_engine
from app.core.database import engine
from app.services.collector import collect_task

# 使用同步 engine 用于 jobstore
sync_engine = create_engine(str(engine.url).replace("+asyncpg", ""))
jobstores = {'default': SQLAlchemyJobStore(engine=sync_engine)}

scheduler = AsyncIOScheduler(jobstores=jobstores)


async def load_existing_tasks():
    from sqlalchemy import select
    from app.models.task import CollectionTask
    from app.core.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(CollectionTask).where(CollectionTask.enabled == True))
        tasks = result.scalars().all()

        for task in tasks:
            scheduler.add_job(
                collect_task,
                'interval',
                seconds=task.interval_seconds,
                args=[task.id],
                id=f"task_{task.id}",
                replace_existing=True
            )