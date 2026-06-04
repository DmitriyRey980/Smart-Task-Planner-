from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, index=True)
    category = Column(String, default="другое")
    estimated_time = Column(Integer, default=30)  # в минутах
    status = Column(String, default="в работе")  # в работе, выполненные, архив