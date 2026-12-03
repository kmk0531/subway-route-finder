from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.community import (
    PostCreate, PostUpdate, PostResponse, PostDetailResponse,
    CommentCreate, CommentResponse, PostCategory
)
from app.services import community_service

router = APIRouter(prefix="/posts", tags=["Community (역별 맛집/꿀팁)"])

@router.get("", response_model=List[PostResponse], summary="역별 커뮤니티 게시글 목록 조회 및 검색")
def list_posts(
    station_id: Optional[int] = Query(None, description="특정 역 ID로 필터링"),
    station_name: Optional[str] = Query(None, description="특정 역 이름으로 필터링 (예: 강남)"),
    category: Optional[PostCategory] = Query(None, description="카테고리 필터 ('맛집', '꿀팁', '기타')"),
    query: Optional[str] = Query(None, description="제목, 내용 또는 역 이름 검색어"),
    db: Session = Depends(get_db)
):
    return community_service.get_posts(
        db=db,
        station_id=station_id,
        station_name=station_name,
        category=category,
        query=query
    )

@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED, summary="새 맛집/꿀팁 게시글 등록")
def create_post(
    data: PostCreate,
    db: Session = Depends(get_db)
):
    return community_service.create_post(db, data)

@router.get("/{post_id}", response_model=PostDetailResponse, summary="게시글 상세 및 댓글 조회")
def get_post_detail(post_id: int, db: Session = Depends(get_db)):
    return community_service.get_post_detail(db, post_id)

@router.put("/{post_id}", response_model=PostResponse, summary="게시글 수정")
def update_post(post_id: int, data: PostUpdate, db: Session = Depends(get_db)):
    return community_service.update_post(db, post_id, data)

@router.delete("/{post_id}", summary="게시글 삭제")
def delete_post(post_id: int, db: Session = Depends(get_db)):
    return community_service.delete_post(db, post_id)

@router.post("/{post_id}/like", response_model=PostResponse, summary="게시글 좋아요(+1)")
def like_post(post_id: int, db: Session = Depends(get_db)):
    return community_service.like_post(db, post_id)

@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED, summary="댓글 작성")
def add_comment(post_id: int, data: CommentCreate, db: Session = Depends(get_db)):
    return community_service.add_comment(db, post_id, data)

@router.delete("/comments/{comment_id}", summary="댓글 삭제")
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    return community_service.delete_comment(db, comment_id)
