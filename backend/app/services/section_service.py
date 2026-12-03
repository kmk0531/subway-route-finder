from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.station import Section, Line, Station, LineStation
from app.schemas.section import SectionCreate, SectionUpdate, SectionResponse
from fastapi import HTTPException, status

def to_section_response(section: Section) -> SectionResponse:
    return SectionResponse(
        id=section.id,
        line_id=section.line_id,
        line_name=section.line.name if section.line else None,
        from_station_id=section.from_station_id,
        from_station_name=section.from_station.name if section.from_station else None,
        to_station_id=section.to_station_id,
        to_station_name=section.to_station.name if section.to_station else None,
        duration_minutes=section.duration_minutes,
        created_at=section.created_at
    )

def get_sections(db: Session, line_id: Optional[int] = None) -> List[SectionResponse]:
    q = db.query(Section)
    if line_id is not None:
        q = q.filter(Section.line_id == line_id)
    sections = q.order_by(Section.id).all()
    return [to_section_response(s) for s in sections]

def get_section_by_id(db: Session, section_id: int) -> Section:
    section = db.query(Section).filter(Section.id == section_id).first()
    if not section:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {section_id}인 구간을 찾을 수 없습니다."
        )
    return section

def create_section(db: Session, data: SectionCreate) -> SectionResponse:
    if data.from_station_id == data.to_station_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="출발역과 도착역은 서로 달라야 합니다."
        )
    if data.duration_minutes <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="소요 시간은 1분 이상이어야 합니다."
        )

    # 존재 확인
    line = db.query(Line).filter(Line.id == data.line_id).first()
    if not line:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"노선 ID {data.line_id}를 찾을 수 없습니다.")

    from_st = db.query(Station).filter(Station.id == data.from_station_id).first()
    if not from_st:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"출발역 ID {data.from_station_id}를 찾을 수 없습니다.")

    to_st = db.query(Station).filter(Station.id == data.to_station_id).first()
    if not to_st:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"도착역 ID {data.to_station_id}를 찾을 수 없습니다.")

    # 중복 구간 확인
    existing = db.query(Section).filter(
        Section.line_id == data.line_id,
        Section.from_station_id == data.from_station_id,
        Section.to_station_id == data.to_station_id
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="해당 노선에 동일한 출발역-도착역 구간이 이미 존재합니다."
        )

    # 노선-역 매핑 자동 보장
    for st_id in [data.from_station_id, data.to_station_id]:
        mapping = db.query(LineStation).filter(
            LineStation.line_id == data.line_id,
            LineStation.station_id == st_id
        ).first()
        if not mapping:
            db.add(LineStation(line_id=data.line_id, station_id=st_id))

    section = Section(
        line_id=data.line_id,
        from_station_id=data.from_station_id,
        to_station_id=data.to_station_id,
        duration_minutes=data.duration_minutes
    )
    db.add(section)
    db.commit()
    db.refresh(section)
    return to_section_response(section)

def update_section(db: Session, section_id: int, data: SectionUpdate) -> SectionResponse:
    section = get_section_by_id(db, section_id)
    line_id = data.line_id if data.line_id is not None else section.line_id
    from_st_id = data.from_station_id if data.from_station_id is not None else section.from_station_id
    to_st_id = data.to_station_id if data.to_station_id is not None else section.to_station_id
    duration = data.duration_minutes if data.duration_minutes is not None else section.duration_minutes

    if from_st_id == to_st_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="출발역과 도착역은 서로 달라야 합니다.")
    if duration <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="소요 시간은 1분 이상이어야 합니다.")

    # 중복 체크
    dup = db.query(Section).filter(
        Section.line_id == line_id,
        Section.from_station_id == from_st_id,
        Section.to_station_id == to_st_id,
        Section.id != section.id
    ).first()
    if dup:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="해당 노선에 동일한 출발역-도착역 구간이 이미 존재합니다.")

    section.line_id = line_id
    section.from_station_id = from_st_id
    section.to_station_id = to_st_id
    section.duration_minutes = duration

    # 노선-역 매핑 보장
    for st_id in [from_st_id, to_st_id]:
        mapping = db.query(LineStation).filter(
            LineStation.line_id == line_id,
            LineStation.station_id == st_id
        ).first()
        if not mapping:
            db.add(LineStation(line_id=line_id, station_id=st_id))

    db.commit()
    db.refresh(section)
    return to_section_response(section)

def delete_section(db: Session, section_id: int) -> dict:
    section = get_section_by_id(db, section_id)
    db.delete(section)
    db.commit()
    return {"message": f"구간 ID {section_id}가 삭제되었습니다."}

