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

