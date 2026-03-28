from pydantic import BaseModel
from typing import Optional

class DataPointBase(BaseModel):
    device_id: int
    name: str
    register_type: str
    address: int
    count: int = 1
    data_type: str = "int16"
    scale: float = 1.0
    unit: str = ""
    enabled: bool = True

class DataPointCreate(DataPointBase):
    pass

class DataPointRead(DataPointBase):
    id: int

    class Config:
        from_attributes = True