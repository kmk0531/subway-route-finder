import csv
import io
from typing import List, Tuple
from sqlalchemy.orm import Session
from app.models.station import Line, Station, LineStation, Section
from app.schemas.csv_upload import CSVRowError, CSVUploadResponse

def parse_and_register_csv(db: Session, file_content: str) -> CSVUploadResponse:
    """
    CSV 형식: [역 이름, 노선, 다음 역, 소요시간(분)]
    잘못된 행은 건너뛰지 않고 행 번호와 사유를 모아 반환하며,
    정상적인 행은 DB에 올바르게 등록한다.
    """
    lines_cache = {l.name: l for l in db.query(Line).all()}
    stations_cache = {s.name: s for s in db.query(Station).all()}
    
    # string io로 csv reader 생성
    reader = csv.reader(io.StringIO(file_content.strip()))
    
    errors: List[CSVRowError] = []
    success_count = 0
    total_rows = 0

    row_index = 0
    for row in reader:
        row_index += 1
        
        # 빈 행 무시
        if not row or not any(field.strip() for field in row):
            continue
        
        # 헤더 행 감지 (소요시간 컬럼이 숫자가 아니거나 '소요'/'시간'/'duration'/'역' 포함)
        if row_index == 1:
            first_col = row[0].strip().lower()
            last_col = row[-1].strip().lower() if len(row) > 3 else ""
            if any(h in first_col for h in ["역", "station", "출발"]) and not last_col.isdigit():
                # 헤더 라인은 건너뜀
                continue

        total_rows += 1
        raw_line_str = ",".join(row)

        if len(row) < 4:
            errors.append(CSVRowError(
                row_number=row_index,
                raw_data=raw_line_str,
                reason=f"열 개수가 부족합니다. (필요: 4개, 현재: {len(row)}개)"
            ))
            continue

        from_name = row[0].strip()
        line_name = row[1].strip()
        to_name = row[2].strip()
        duration_str = row[3].strip()

        # 유효성 검사
        if not from_name:
            errors.append(CSVRowError(row_number=row_index, raw_data=raw_line_str, reason="출발역 이름이 비어 있습니다."))
            continue
        if not line_name:
            errors.append(CSVRowError(row_number=row_index, raw_data=raw_line_str, reason="노선 이름이 비어 있습니다."))
            continue
        if not to_name:
            errors.append(CSVRowError(row_number=row_index, raw_data=raw_line_str, reason="도착역 이름이 비어 있습니다."))
            continue
        if from_name == to_name:
            errors.append(CSVRowError(row_number=row_index, raw_data=raw_line_str, reason="출발역과 도착역이 같습니다."))
            continue

        try:
            duration = int(duration_str)
            if duration <= 0:
                errors.append(CSVRowError(row_number=row_index, raw_data=raw_line_str, reason="소요시간은 1 이상의 정수여야 합니다."))
                continue
        except ValueError:
            errors.append(CSVRowError(row_number=row_index, raw_data=raw_line_str, reason=f"소요시간이 올바른 정수 형식이 아닙니다: '{duration_str}'"))
            continue

        # DB 반영 (Get or create)
        try:
            # 1. 노선
            if line_name in lines_cache:
                line_obj = lines_cache[line_name]
            else:
                line_obj = Line(name=line_name)
                db.add(line_obj)
                db.flush()
                lines_cache[line_name] = line_obj

            # 2. 출발역
            if from_name in stations_cache:
                from_obj = stations_cache[from_name]
            else:
                from_obj = Station(name=from_name)
                db.add(from_obj)
                db.flush()
                stations_cache[from_name] = from_obj

            # 3. 도착역
            if to_name in stations_cache:
                to_obj = stations_cache[to_name]
            else:
                to_obj = Station(name=to_name)
                db.add(to_obj)
                db.flush()
                stations_cache[to_name] = to_obj

            # 4. 노선-역 매핑
            for st in [from_obj, to_obj]:
                mapping = db.query(LineStation).filter(
                    LineStation.line_id == line_obj.id,
                    LineStation.station_id == st.id
                ).first()
                if not mapping:
                    mapping = LineStation(line_id=line_obj.id, station_id=st.id)
                    db.add(mapping)
                    db.flush()

            # 5. 구간 (방안 A: 단방향 저장)
            section = db.query(Section).filter(
                Section.line_id == line_obj.id,
                Section.from_station_id == from_obj.id,
                Section.to_station_id == to_obj.id
            ).first()

            if section:
                section.duration_minutes = duration
            else:
                section = Section(
                    line_id=line_obj.id,
                    from_station_id=from_obj.id,
                    to_station_id=to_obj.id,
                    duration_minutes=duration
                )
                db.add(section)

            db.commit()
            success_count += 1

        except Exception as e:
            db.rollback()
            errors.append(CSVRowError(
                row_number=row_index,
                raw_data=raw_line_str,
                reason=f"데이터베이스 저장 중 오류: {str(e)}"
            ))

    message = f"총 {total_rows}개 행 중 {success_count}건 등록 성공, {len(errors)}건 실패."
    return CSVUploadResponse(
        total_rows=total_rows,
        success_count=success_count,
        failed_count=len(errors),
        errors=errors,
        message=message
    )

