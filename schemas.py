from typing import List
from pydantic import BaseModel, ConfigDict, Field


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
    comments: List[dict] = []

    model_config = ConfigDict(from_attributes=True)