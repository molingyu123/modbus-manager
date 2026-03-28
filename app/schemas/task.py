from pydantic import BaseModel

class TaskBase(BaseModel):
    device_id: int
    interval_seconds: int = 10
    enabled: bool = True

class TaskCreate(TaskBase):
    pass

class TaskRead(TaskBase):
    id: int

    class Config:
        from_attributes = True