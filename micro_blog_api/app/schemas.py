from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str
    password: str
    bio: Optional[str] = None


class PostCreate(BaseModel):
    content: str
    parent_id: Optional[int] = None


class PostOut(BaseModel):
    id: int
    user_id: int
    content: str
    parent_id: Optional[int]
    created_at: datetime
    likes: int = 0
    replies: List["PostOut"] = []

    class Config:
        orm_mode = True
