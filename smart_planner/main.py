from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
import os

import models
import schemas
import ai_service
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)

# Принудительно заставляем FastAPI отдавать JSON в UTF-8 без экранирования кириллицы
app = FastAPI(
    title="Smart Task Planner API",
    default_response_class=JSONResponse
)


@app.get("/")
def read_index():
    return FileResponse("static/index.html")


@app.get("/api/tasks", response_model=list[schemas.TaskResponse])
def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(models.Task).all()
    # Возвращаем кастомный JSONResponse, чтобы русский текст не ломался
    return JSONResponse(content=[schemas.TaskResponse.from_orm(t).dict() for t in tasks])


@app.post("/api/tasks", response_model=schemas.TaskResponse)
async def create_task(task: schemas.TaskCreate, db: Session = Depends(get_db)):
    try:
        category, estimated_time = await ai_service.analyze_task_smart(task.description)
    except Exception:
        category, estimated_time = "другое", 30

    db_task = models.Task(
        title=task.title,
        description=task.description,
        category=category,
        estimated_time=estimated_time,
        status="в работе"
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)

    return JSONResponse(content=schemas.TaskResponse.from_orm(db_task).dict())


@app.put("/api/tasks/{task_id}/status", response_model=schemas.TaskResponse)
def update_task_status(task_id: int, payload: schemas.TaskUpdateStatus, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    db_task.status = payload.status
    db.commit()
    db.refresh(db_task)
    return JSONResponse(content=schemas.TaskResponse.from_orm(db_task).dict())


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(db_task)
    db.commit()
    return JSONResponse(content={"status": "success", "message": "Задача удалена"})


if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")