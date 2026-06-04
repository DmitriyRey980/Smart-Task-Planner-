from pydantic import BaseModel
from typing import Optional

class TaskBase(BaseModel):
    title: str
    description: str

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    category: str
    estimated_time: int
    status: str

    class Config:
        from_attributes = True

class TaskUpdateStatus(BaseModel):
    status: str