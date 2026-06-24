from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
import os 
from dotenv import load_dotenv

load_dotenv()
# DB 설정
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# DB 모델
class Todo(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    completed = Column(Boolean, default=False)


# 요청 스키마
class TodoCreate(BaseModel):
    title: str
    completed: bool = False


# 테이블 생성
Base.metadata.create_all(bind=engine)

# FastAPI 앱 생성
app = FastAPI(title="Todo API")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# DB 세션
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# 전체 조회
@app.get("/todos")
def get_todos(db: Session = Depends(get_db)):
    return db.query(Todo).all()


# 생성
@app.post("/todos")
def create_todo(
    todo: TodoCreate,
    db: Session = Depends(get_db)
):
    new_todo = Todo(
        title=todo.title,
        completed=todo.completed
    )

    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)

    return new_todo


# 수정
@app.put("/todos/{todo_id}")
def update_todo(
    todo_id: int,
    todo: TodoCreate,
    db: Session = Depends(get_db)
):
    target = db.query(Todo).filter(
        Todo.id == todo_id
    ).first()

    if not target:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    target.title = todo.title
    target.completed = todo.completed

    db.commit()
    db.refresh(target)

    return target


# 삭제
@app.delete("/todos/{todo_id}")
def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db)
):
    target = db.query(Todo).filter(
        Todo.id == todo_id
    ).first()

    if not target:
        raise HTTPException(
            status_code=404,
            detail="Todo not found"
        )

    db.delete(target)
    db.commit()

    return {"message": "Todo deleted"}