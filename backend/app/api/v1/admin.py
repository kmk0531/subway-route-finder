from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Body, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import get_current_admin
from app.schemas.auth import TokenPayload
from app.schemas.csv_upload import CSVUploadResponse
from app.services.csv_service import parse_and_register_csv
from app.services.graph_service import load_subway_graph

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.post("/upload-csv", response_model=CSVUploadResponse, summary="[관리자] CSV 파일 일괄 등록")
async def upload_csv(
    file: UploadFile = File(..., description="전철 구간 데이터 CSV 파일"),
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    CSV 파일을 업로드하여 역, 노선, 구간을 일괄 등록합니다.
    형식: [역 이름, 노선, 다음 역, 소요시간(분)]
    - 잘못된 행은 건너뛰지 않고 행 번호와 사유를 모아 반환합니다.
    - 유효한 행은 정상적으로 데이터베이스에 등록됩니다.
    """
    if not file.filename.endswith(('.csv', '.txt')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CSV 파일(.csv, .txt)만 업로드 가능합니다."
        )
    
    contents = await file.read()
    try:
        text = contents.decode("utf-8-sig")  # utf-8 및 BOM 지원
    except UnicodeDecodeError:
        try:
            text = contents.decode("cp949")  # 한글 윈도우 인코딩 지원
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="파일 인코딩을 UTF-8 또는 CP949로 인식할 수 없습니다."
            )
            
    return parse_and_register_csv(db, text)

@router.post("/import-csv-text", response_model=CSVUploadResponse, summary="[관리자] CSV 텍스트 직접 일괄 등록 (curl/API 테스트용)")
def import_csv_text(
    csv_text: str = Body(..., media_type="text/plain", description="CSV 텍스트 본문"),
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    curl이나 테스트 도구에서 파일 업로드 없이 raw CSV 텍스트를 Body에 직접 담아 일괄 등록합니다.
    """
    return parse_and_register_csv(db, csv_text)

@router.get("/graph", response_model=Dict[str, Any], summary="[관리자/알고리즘 연동용] 인접 리스트 그래프 로딩 결과")
def get_graph_data(
    db: Session = Depends(get_db),
    admin: TokenPayload = Depends(get_current_admin)
):
    """
    DB에서 구간 및 역 데이터를 읽어 양방향 인접 리스트(팀원 B가 사용할 그래프 구조)로 반환합니다.
    """
    return load_subway_graph(db)

