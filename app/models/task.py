from sqlalchemy import Column, Integer, Boolean, ForeignKey
from app.core.database import Base

class CollectionTask(Base):
    __tablename__ = "collection_tasks"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    interval_seconds = Column(Integer, default=10)
    enabled = Column(Boolean, default=True)