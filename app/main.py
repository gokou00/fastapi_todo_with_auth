from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List
from . import models, schemas, crud, auth
from .database import get_db, engine, SessionLocal
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta

#Create all tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Todo API",version="1.0.0")

@app.get("/")
def read_root():
    return {"message": "Welcome to the Todo API version 2.0 that uses OAuth2PasswordRequestForm for authentication"}

@app.post("users/", response_model=schemas.User, status_code=status.HTTP_201_CREATED, tags=["Auth"])
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db, user=user)


@app.post("/token", response_model=schemas.Token, tags=["Auth"])
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, username=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials", headers={"WWW-Authenticate": "Bearer"})
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/todos/",response_model=schemas.Todo, status_code=status.HTTP_201_CREATED,tags=["Todos"])
def create_new_todo(todo: schemas.TodoCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(auth.get_current_user)):
    return crud.create_todo(db, todo=todo, user_id=current_user.id)


@app.get("/todos/",response_model=List[schemas.Todo],tags=["Todos"])
def read_all_todos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: schemas.User = Depends(auth.get_current_user)):
    todos = crud.get_todos(db, skip=skip, limit=limit, user_id=current_user.id)
    return todos

@app.get("/todos/{todo_id}",response_model=schemas.Todo,tags=["Todos"])
def read_one_todo(todo_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(auth.get_current_user)):
    db_todo = crud.get_todo(db, todo_id, user_id=current_user.id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo

@app.put("/todos/{todo_id}",response_model=schemas.Todo,tags=["Todos"])
def update_todo(todo_id: int, todo: schemas.TodoCreate, db: Session = Depends(get_db), current_user: schemas.User = Depends(auth.get_current_user)):
    db_todo = crud.update_todo(db, todo_id, todo, user_id=current_user.id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo

@app.delete("/todos/{todo_id}",status_code=status.HTTP_204_NO_CONTENT,tags=["Todos"])
def delete_existing_todo(todo_id: int, db: Session = Depends(get_db), current_user: schemas.User = Depends(auth.get_current_user)):
    db_todo = crud.delete_todo(db, todo_id, user_id=current_user.id)
    if db_todo is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return {"detail": "Todo deleted successfully"}