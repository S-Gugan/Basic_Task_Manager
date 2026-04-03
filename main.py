from fastapi import FastAPI, Depends
from models import Task
from database import Base, engine, SessionLocal
from sqlalchemy.orm import Session
from database_models import DBTask

app = FastAPI()

Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/tasks")
def read_root(db: Session = Depends(get_db)) -> list[Task]:
    return db.query(DBTask).all()

@app.post("/tasks")
def create_task(task: Task, db: Session = Depends(get_db)):
    new_task = DBTask(title=task.title, description=task.description, completed=task.completed)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@app.get("/tasks/{id}")
def read_task(id: int, db: Session = Depends(get_db)):
    task = db.query(DBTask).filter(DBTask.id == id).first()
    if task:
        return task
    return {"error": "Task not found"}

@app.put("/tasks/{id}")
def update_task(id: int, updated_task: Task, db: Session = Depends(get_db)):
    task = db.query(DBTask).filter(DBTask.id == id).first()
    if task:
        task.title = updated_task.title
        task.description = updated_task.description
        task.completed = updated_task.completed
        db.commit()
        db.refresh(task)
        return task
    return {"error": "Task not found"}

@app.delete("/tasks/{id}")
def delete_task(id: int, db: Session = Depends(get_db)):
    task = db.query(DBTask).filter(DBTask.id == id).first()
    if task:
        db.delete(task)
        db.commit()
        return {"message": "Task deleted"}
    return {"error": "Task not found"} 
