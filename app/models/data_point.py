from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from app.core.database import Base

class DataPoint(Base):
    __tablename__ = "data_points"
    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"))
    name = Column(String, nullable=False)
    register_type = Column(String, nullable=False)  # holding / input
    address = Column(Integer, nullable=False)
    count = Column(Integer, default=1)
    data_type = Column(String, default="int16")     # int16, uint16, float32
    scale = Column(Float, default=1.0)
    unit = Column(String, default="")
    enabled = Column(Boolean, default=True)