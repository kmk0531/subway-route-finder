from typing import Literal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.route import RouteResponse
from app.services.route_service import search_route

router = APIRouter(prefix="/routes", tags=["Routes"])

@router.get("", response_model=RouteResponse, summary="전철 최단 경로 검색")
def get_route(
    from_station: str = Query(..., alias="from", description="출발역 이름"),
    to_station: str = Query(..., alias="to", description="도착역 이름"),
    mode: Literal["min_time", "min_stops", "min_time_transfer"] = Query(
        "min_time",
        description="경로 탐색 모드: 'min_time'(최소시간), 'min_stops'(최소정거장), 'min_time_transfer'(환승5분가산 최소시간)"
    ),
    db: Session = Depends(get_db)
):
    """
    출발역과 도착역, 그리고 탐색 모드(최소시간/최소정거장/환승가산)를 입력받아
    최적의 경로와 소요시간, 정거장 수, 환승 정보를 반환합니다.
    (프론트엔드 연동용 공개 API)
    """
    return search_route(
        db=db,
        from_station=from_station,
        to_station=to_station,
        mode=mode
    )
