# app/core/scheduler.py
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from app.services.collector import collect_task
from app.core.config import settings


jobstores = {
    'default': SQLAlchemyJobStore(url='postgresql://postgres:123456@localhost:5432/modus_db')
}

scheduler = AsyncIOScheduler(jobstores=jobstores)


async def load_existing_tasks():
    """从数据库加载已有任务到调度器"""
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