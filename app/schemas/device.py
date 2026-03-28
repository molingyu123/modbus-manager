from pydantic import BaseModel
from typing import Optional

class DeviceBase(BaseModel):
    name: str
    ip: str
    port: int = 502
    slave_id: int = 1

class DeviceCreate(DeviceBase):
    pass

class DeviceRead(DeviceBase):
    id: int
    status: str

    class Config:
        from_attributes = True