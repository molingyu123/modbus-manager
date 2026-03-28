from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.data_point import DataPointCreate, DataPointRead
from app.models.data_point import DataPoint
from sqlalchemy import select

router = APIRouter()

@router.post("/", response_model=DataPointRead)
async def create_data_point(dp: DataPointCreate, db: AsyncSession = Depends(get_db)):
    db_dp = DataPoint(**dp.dict())
    db.add(db_dp)
    await db.commit()
    await db.refresh(db_dp)
    return db_dp

@router.get("/", response_model=list[DataPointRead])
async def list_data_points(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DataPoint))
    return result.scalars().all()