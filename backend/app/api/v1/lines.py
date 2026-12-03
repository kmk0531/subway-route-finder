from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_admin
from app.schemas.auth import TokenPayload
from app.schemas.line import LineCreate, LineUpdate, LineResponse
from app.services import line_service

router = APIRouter(prefix="/lines", tags=["Lines"])

@router.get("", response_model=List[LineResponse], summary="노선 목록 조회")
def list_lines(db: Session = Depends(get_db)):
    return line_service.get_lines(db)

@router.get("/{line_id}", response_model=LineResponse, summary="노선 단건 조회")
def get_line(line_id: int, db: Session = Depends(get_db)):
    return line_service.get_line_by_id(db, line_id)

@router.post("", response_model=LineResponse, status_code=status.HTTP_201_CREATED, summary="[관리자] 신규 노선 등록")
def create_line(
    data: LineCreate,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    return line_service.create_line(db, data)

@router.put("/{line_id}", response_model=LineResponse, summary="[관리자] 노선 정보 수정")
def update_line(
    line_id: int,
    data: LineUpdate,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    return line_service.update_line(db, line_id, data)

@router.delete("/{line_id}", summary="[관리자] 노선 삭제")
def delete_line(
    line_id: int,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    return line_service.delete_line(db, line_id)

