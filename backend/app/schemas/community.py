from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, ConfigDict, Field

PostCategory = Literal["맛집", "꿀팁", "기타"]

class CommentCreate(BaseModel):
    author_name: str = Field(..., min_length=1, max_length=50, description="작성자 닉네임")
    content: str = Field(..., min_length=1, description="댓글 내용")

class CommentResponse(BaseModel):
    id: int
    post_id: int
    author_name: str
    content: str
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class PostCreate(BaseModel):
    station_id: Optional[int] = Field(None, description="역 ID (station_name과 둘 중 하나 필수)")
    station_name: Optional[str] = Field(None, description="역 이름 (예: 강남, 홍대입구)")
    category: PostCategory = Field("꿀팁", description="카테고리: '맛집', '꿀팁', '기타'")
    title: str = Field(..., min_length=1, max_length=100, description="제목")
    content: str = Field(..., min_length=1, description="본문 내용")
    author_name: str = Field(..., min_length=1, max_length=50, description="작성자 닉네임")

class PostUpdate(BaseModel):
    category: Optional[PostCategory] = None
    title: Optional[str] = Field(None, min_length=1, max_length=100)
    content: Optional[str] = Field(None, min_length=1)

class PostResponse(BaseModel):
    id: int
    station_id: int
    station_name: Optional[str] = None
    category: str
    title: str
    content: str
    author_name: str
    likes_count: int = 0
    comments_count: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class PostDetailResponse(PostResponse):
    comments: List[CommentResponse] = []
