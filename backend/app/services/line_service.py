from typing import List
from sqlalchemy.orm import Session
from app.models.station import Line
from app.schemas.line import LineCreate, LineUpdate, LineResponse
from fastapi import HTTPException, status

def get_lines(db: Session) -> List[LineResponse]:
    lines = db.query(Line).order_by(Line.id).all()
    return [LineResponse.model_validate(l) for l in lines]

def get_line_by_id(db: Session, line_id: int) -> Line:
    line = db.query(Line).filter(Line.id == line_id).first()
    if not line:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"ID가 {line_id}인 노선을 찾을 수 없습니다."
        )
    return line

def create_line(db: Session, data: LineCreate) -> LineResponse:
    name_trimmed = data.name.strip()
    existing = db.query(Line).filter(Line.name == name_trimmed).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"이미 존재하는 노선 이름입니다: {name_trimmed}"
        )
    line = Line(name=name_trimmed)
    db.add(line)
    db.commit()
    db.refresh(line)
    return LineResponse.model_validate(line)

def update_line(db: Session, line_id: int, data: LineUpdate) -> LineResponse:
    line = get_line_by_id(db, line_id)
    if data.name is not None:
        trimmed = data.name.strip()
        if trimmed != line.name:
            dup = db.query(Line).filter(Line.name == trimmed).first()
            if dup:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"이미 존재하는 노선 이름입니다: {trimmed}"
                )
            line.name = trimmed
    db.commit()
    db.refresh(line)
    return LineResponse.model_validate(line)

def delete_line(db: Session, line_id: int) -> dict:
    line = get_line_by_id(db, line_id)
    db.delete(line)
    db.commit()
    return {"message": f"노선 '{line.name}' (ID: {line_id})이 삭제되었습니다."}

