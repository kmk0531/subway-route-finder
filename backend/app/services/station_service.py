from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.station import Station, Line, LineStation
from app.schemas.station import StationCreate, StationUpdate, StationResponse
from fastapi import HTTPException, status

def to_station_response(station: Station) -> StationResponse:
    lines = [ls.line.name for ls in station.line_stations if ls.line]
    lines.sort()
    line_str = ", ".join(lines)
    return StationResponse(
        id=station.id,
        name=station.name,
        line=line_str,
        lines=lines,
        created_at=station.created_at
    )

def get_stations(db: Session, query: Optional[str] = None) -> List[StationResponse]:
    q = db.query(Station)
    if query and query.strip():
        search = f"%{query.strip()}%"
        # 역 이름 또는 소속 노선명으로 검색
        q = q.outerjoin(Station.line_stations).outerjoin(LineStation.line).filter(
            or_(
                Station.name.like(search),
                Line.name.like(search)
            )
        ).distinct()
    stations = q.order_by(Station.id).all()
    return [to_station_response(s) for s in stations]

def get_station_by_id(db: Session, station_id: int) -> Station:
    station = db.query(Station).filter(Station.id == station_id).first()
    if not station:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {station_id}인 역을 찾을 수 없습니다."
        )
    return station

def create_station(db: Session, data: StationCreate) -> StationResponse:
    existing = db.query(Station).filter(Station.name == data.name.strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"이미 존재하는 역 이름입니다: {data.name}"
        )
    station = Station(name=data.name.strip())
    db.add(station)
    db.flush()

    if data.line_ids:
        for line_id in set(data.line_ids):
            line = db.query(Line).filter(Line.id == line_id).first()
            if not line:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"ID가 {line_id}인 노선이 존재하지 않습니다."
                )
            ls = LineStation(line_id=line.id, station_id=station.id)
            db.add(ls)

    db.commit()
    db.refresh(station)
    return to_station_response(station)

def update_station(db: Session, station_id: int, data: StationUpdate) -> StationResponse:
    station = get_station_by_id(db, station_id)
    if data.name is not None:
        trimmed = data.name.strip()
        if trimmed != station.name:
            dup = db.query(Station).filter(Station.name == trimmed).first()
            if dup:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"이미 존재하는 역 이름입니다: {trimmed}"
                )
            station.name = trimmed

    if data.line_ids is not None:
        # 기존 매핑 삭제 후 새 매핑 추가
        db.query(LineStation).filter(LineStation.station_id == station.id).delete()
        for line_id in set(data.line_ids):
            line = db.query(Line).filter(Line.id == line_id).first()
            if not line:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"ID가 {line_id}인 노선이 존재하지 않습니다."
                )
            ls = LineStation(line_id=line.id, station_id=station.id)
            db.add(ls)

    db.commit()
    db.refresh(station)
    return to_station_response(station)

def delete_station(db: Session, station_id: int) -> dict:
    station = get_station_by_id(db, station_id)
    db.delete(station)
    db.commit()
    return {"message": f"역 '{station.name}' (ID: {station_id})이 삭제되었습니다."}

