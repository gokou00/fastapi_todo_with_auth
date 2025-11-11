from pydantic import BaseModel
from typing import Optional, List




class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    class Config:
        from_attributes = True
    


#base schema for a Todo item
class TodoBase(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


#Schema for creating a Todo item no id needed
class TodoCreate(TodoBase):
    pass

#schema for reading a Todo item including id
class Todo(TodoBase):
    id: int
    owner_id: int

    class Config:
        from_attributes = True



class UserWithTodos(User):
    todos: List[Todo] = []
    class Config:
        from_attributes = True