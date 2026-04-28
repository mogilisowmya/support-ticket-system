from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    created_at: Optional[datetime]

    class Config:
        orm_mode = True


class TicketCreate(BaseModel):
    title: str
    description: str
    priority: str
    created_by: int


class TicketResponse(BaseModel):
    id: int
    title: str
    description: str
    status: str
    priority: str
    created_by: int
    assigned_to: Optional[int]

    class Config:
        orm_mode = True


class CommentCreate(BaseModel):
    ticket_id: int
    author_id: int
    message: str


class CommentResponse(BaseModel):
    id: int
    ticket_id: int
    author_id: int
    message: str

    class Config:
        orm_mode = True
class TicketStatusUpdate(BaseModel):
    status: str


class TicketAssign(BaseModel):
    assigned_to: int

class TicketUpdate(BaseModel):
    title: str
    description: str
    priority: str
    user_id: int