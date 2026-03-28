from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.task import TaskCreate, TaskRead
from app.models.task import CollectionTask
from app.core.scheduler import scheduler
from sqlalchemy import select

router = APIRouter()


@router.post("/", response_model=TaskRead)
async def create_task(task: TaskCreate, db: AsyncSession = Depends(get_db)):
    db_task = CollectionTask(**task.dict())
    db.add(db_task)
    await db.commit()
    await db.refresh(db_task)

    # 动态添加调度任务
    if db_task.enabled:
        scheduler.add_job(
            "app.services.collector:collect_task",
            'interval',
            seconds=db_task.interval_seconds,
            args=[db_task.id],
            id=f"task_{db_task.id}",
            replace_existing=True
        )
    return db_task