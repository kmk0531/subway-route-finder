from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException, status
from app.models.station import Station
from app.models.community import StationPost, StationComment
from app.schemas.community import (
    PostCreate, PostUpdate, PostResponse, PostDetailResponse,
    CommentCreate, CommentResponse
)

def to_post_response(post: StationPost) -> PostResponse:
    return PostResponse(
        id=post.id,
        station_id=post.station_id,
        station_name=post.station.name if post.station else None,
        category=post.category,
        title=post.title,
        content=post.content,
        author_name=post.author_name,
        likes_count=post.likes_count,
        comments_count=len(post.comments) if post.comments else 0,
        created_at=post.created_at,
        updated_at=post.updated_at
    )

def to_post_detail(post: StationPost) -> PostDetailResponse:
    comments = [CommentResponse.model_validate(c) for c in post.comments]
    return PostDetailResponse(
        id=post.id,
        station_id=post.station_id,
        station_name=post.station.name if post.station else None,
        category=post.category,
        title=post.title,
        content=post.content,
        author_name=post.author_name,
        likes_count=post.likes_count,
        comments_count=len(comments),
        created_at=post.created_at,
        updated_at=post.updated_at,
        comments=comments
    )

def get_posts(
    db: Session,
    station_id: Optional[int] = None,
    station_name: Optional[str] = None,
    category: Optional[str] = None,
    query: Optional[str] = None
) -> List[PostResponse]:
    q = db.query(StationPost).join(Station)

    if station_id is not None:
        q = q.filter(StationPost.station_id == station_id)

    if station_name and station_name.strip():
        q = q.filter(Station.name == station_name.strip())

    if category and category.strip():
        q = q.filter(StationPost.category == category.strip())

    if query and query.strip():
        search = f"%{query.strip()}%"
        q = q.filter(
            or_(
                StationPost.title.like(search),
                StationPost.content.like(search),
                Station.name.like(search)
            )
        )

    posts = q.order_by(StationPost.created_at.desc(), StationPost.id.desc()).all()
    return [to_post_response(p) for p in posts]

def get_post_by_id(db: Session, post_id: int) -> StationPost:
    post = db.query(StationPost).filter(StationPost.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {post_id}인 게시글을 찾을 수 없습니다."
        )
    return post

def get_post_detail(db: Session, post_id: int) -> PostDetailResponse:
    post = get_post_by_id(db, post_id)
    return to_post_detail(post)

def create_post(db: Session, data: PostCreate) -> PostResponse:
    station = None
    if data.station_id is not None:
        station = db.query(Station).filter(Station.id == data.station_id).first()
    elif data.station_name and data.station_name.strip():
        station = db.query(Station).filter(Station.name == data.station_name.strip()).first()
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="station_id 또는 station_name 중 하나는 반드시 입력해야 합니다."
        )

    if not station:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="해당 역을 찾을 수 없습니다."
        )

    post = StationPost(
        station_id=station.id,
        category=data.category,
        title=data.title.strip(),
        content=data.content.strip(),
        author_name=data.author_name.strip()
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return to_post_response(post)

def update_post(db: Session, post_id: int, data: PostUpdate) -> PostResponse:
    post = get_post_by_id(db, post_id)
    if data.category is not None:
        post.category = data.category
    if data.title is not None:
        post.title = data.title.strip()
    if data.content is not None:
        post.content = data.content.strip()

    db.commit()
    db.refresh(post)
    return to_post_response(post)

def delete_post(db: Session, post_id: int) -> dict:
    post = get_post_by_id(db, post_id)
    db.delete(post)
    db.commit()
    return {"message": f"게시글 ID {post_id}가 삭제되었습니다."}

def like_post(db: Session, post_id: int) -> PostResponse:
    post = get_post_by_id(db, post_id)
    post.likes_count += 1
    db.commit()
    db.refresh(post)
    return to_post_response(post)

def add_comment(db: Session, post_id: int, data: CommentCreate) -> CommentResponse:
    post = get_post_by_id(db, post_id)
    comment = StationComment(
        post_id=post.id,
        author_name=data.author_name.strip(),
        content=data.content.strip()
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return CommentResponse.model_validate(comment)

def delete_comment(db: Session, comment_id: int) -> dict:
    comment = db.query(StationComment).filter(StationComment.id == comment_id).first()
    if not comment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {comment_id}인 댓글을 찾을 수 없습니다."
        )
    db.delete(comment)
    db.commit()
    return {"message": f"댓글 ID {comment_id}가 삭제되었습니다."}
