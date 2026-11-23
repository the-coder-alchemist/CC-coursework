from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class PostCreate(BaseModel):
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    topics: List[str]
    expires_at: str


class PostResponse(BaseModel):
    id: int
    author: str
    title: str
    body: str
    topics: List[str]
    created_at: str
    expires_at: str
    status: str
    likes: int
    dislikes: int
    comments: List["CommentResponse"] = []

    model_config = ConfigDict(from_attributes=True)    


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class CommentCreate(BaseModel):
    body: str = Field(min_length=1)


class CommentResponse(BaseModel):
    id: int
    author: str
    body: str
    created_at: str

    model_config = ConfigDict(from_attributes=True)


class ReactionCreate(BaseModel):
    value: str  # "like" or "dislike"


PostResponse.model_rebuild()
