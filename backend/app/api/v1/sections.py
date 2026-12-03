from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_admin
from app.schemas.auth import TokenPayload
from app.schemas.section import SectionCreate, SectionUpdate, SectionResponse
from app.services import section_service

router = APIRouter(prefix="/sections", tags=["Sections"])

@router.get("", response_model=List[SectionResponse], summary="구간 목록 조회")
def list_sections(
    line_id: Optional[int] = Query(None, description="특정 노선 ID로 필터링"),
    db: Session = Depends(get_db)
):
    return section_service.get_sections(db, line_id=line_id)

@router.get("/{section_id}", response_model=SectionResponse, summary="구간 단건 조회")
def get_section(section_id: int, db: Session = Depends(get_db)):
    section = section_service.get_section_by_id(db, section_id)
    return section_service.to_section_response(section)

@router.post("", response_model=SectionResponse, status_code=status.HTTP_201_CREATED, summary="[관리자] 신규 구간 등록")
def create_section(
    data: SectionCreate,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    관리자 권한으로 노선 내 두 역 간의 구간(소요시간)을 등록합니다.
    (방안 A: DB에는 단방향으로 저장됩니다.)
    """
    return section_service.create_section(db, data)

@router.put("/{section_id}", response_model=SectionResponse, summary="[관리자] 구간 정보 수정")
def update_section(
    section_id: int,
    data: SectionUpdate,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    return section_service.update_section(db, section_id, data)

@router.delete("/{section_id}", summary="[관리자] 구간 삭제")
def delete_section(
    section_id: int,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    return section_service.delete_section(db, section_id)

