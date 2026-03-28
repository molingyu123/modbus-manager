from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.collected_data import CollectedData

router = APIRouter()

@router.get("/latest")
async def get_latest_data(device_id: int = None, db: AsyncSession = Depends(get_db)):
    query = select(CollectedData).order_by(desc(CollectedData.timestamp))
    if device_id:
        query = query.where(CollectedData.device_id == device_id)
    result = await db.execute(query.limit(50))
    return result.scalars().all()