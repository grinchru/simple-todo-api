from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, ConfigDict
import models
from database import engine, SessionLocal
from typing import Annotated
from sqlalchemy.orm import Session
from sqlalchemy import select

models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DbDep = Annotated[Session, Depends(get_db)]

app = FastAPI()

class NewTask(BaseModel):
    title: str = Field(min_length=3, max_length=50)
    description: str | None = Field(default=None, max_length=200)

class TaskUpdate(BaseModel):
    done: bool

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str | None
    done: bool

@app.post("/tasks", status_code=201, response_model=TaskOut, summary="Создать новую задачу")
def create_task(db: DbDep, task: NewTask):
    db_task = models.Task(title=task.title, description=task.description)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks", response_model=list[TaskOut], summary="Получить список задач")
def get_tasks(db: DbDep, done: bool | None = None):
    query = select(models.Task)
    if done is not None:
        query = query.where(models.Task.done == done)
    return db.scalars(query).all()

@app.get("/tasks/{task_id}", response_model=TaskOut, summary="Получить одну задачу")
def get_task(db: DbDep, task_id: int):
    task = db.get(models.Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task
  
@app.delete("/tasks/{task_id}", status_code=204, summary="Удалить задачу")
def delete_task(db: DbDep, task_id: int):
    task = db.get(models.Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Такой задачи для удаления нет")
    db.delete(task)
    db.commit()

@app.patch("/tasks/{task_id}", response_model=TaskOut, summary="Обновить статус задачи")
def change_status_done(db: DbDep, task_id: int, task_status: TaskUpdate):
    task = db.get(models.Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    task.done = task_status.done
    db.commit()
    db.refresh(task)
    return task
