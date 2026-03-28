from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.core.database import Base

class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    ip = Column(String, nullable=False)
    port = Column(Integer, default=502)
    slave_id = Column(Integer, default=1)
    status = Column(String, default="offline")
    last_seen = Column(DateTime(timezone=True), server_default=func.now())