from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_admin
from app.schemas.auth import TokenPayload
from app.schemas.station import StationCreate, StationUpdate, StationResponse
from app.services import station_service

router = APIRouter(prefix="/stations", tags=["Stations"])

@router.get("", response_model=List[StationResponse], summary="역 목록 조회 및 이름/노선 검색")
def list_stations(
    query: Optional[str] = Query(None, description="역 이름 또는 노선명 검색어"),
    db: Session = Depends(get_db)
):
    """
    모든 역 목록을 조회하거나, 검색어(query)를 통해 역명 또는 소속 노선명으로 필터링합니다.
    (일반 사용자 및 프론트엔드 연동용 공개 API)
    """
    return station_service.get_stations(db, query=query)

@router.get("/{station_id}", response_model=StationResponse, summary="역 단건 조회")
def get_station(station_id: int, db: Session = Depends(get_db)):
    station = station_service.get_station_by_id(db, station_id)
    return station_service.to_station_response(station)

@router.post("", response_model=StationResponse, status_code=status.HTTP_201_CREATED, summary="[관리자] 신규 역 등록")
def create_station(
    data: StationCreate,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    관리자 권한으로 새로운 역을 등록합니다.
    - line_ids를 전달하여 특정 노선들과 연결할 수 있습니다.
    """
    return station_service.create_station(db, data)

@router.put("/{station_id}", response_model=StationResponse, summary="[관리자] 역 정보 수정")
def update_station(
    station_id: int,
    data: StationUpdate,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    관리자 권한으로 역 이름 또는 소속 노선 목록을 수정합니다.
    """
    return station_service.update_station(db, station_id, data)

@router.delete("/{station_id}", summary="[관리자] 역 삭제")
def delete_station(
    station_id: int,
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    관리자 권한으로 역을 삭제합니다.
    """
    return station_service.delete_station(db, station_id)

