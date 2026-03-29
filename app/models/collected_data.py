from sqlalchemy import Column, Integer, Float, DateTime, PrimaryKeyConstraint
from sqlalchemy.sql import func
from app.core.database import Base


class CollectedData(Base):
    __tablename__ = "collected_data"

    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, primary_key=True)
    device_id = Column(Integer, nullable=False, primary_key=True)
    data_point_id = Column(Integer)
    parsed_value = Column(Float)