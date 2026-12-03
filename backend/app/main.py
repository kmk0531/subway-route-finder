import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError
from app.config import settings
from app.database import engine, Base
from app.api.v1 import api_v1_router
import app.models  # 테이블 모델 임포트 보장

logger = logging.getLogger("subway_backend")
logging.basicConfig(level=logging.INFO)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 앱 시작 시 DB 연결 및 테이블 생성
    try:
        Base.metadata.create_all(bind=engine)
        logger.info(f"Database schema initialized successfully. (URL: {settings.DATABASE_URL})")
    except OperationalError as e:
        error_msg = str(e)
        if "Access denied for user" in error_msg:
            logger.error("\n" + "="*80)
            logger.error(" [DB 연결 실패] MySQL 사용자 인증에 실패했습니다.")
            logger.error(f" 현재 DATABASE_URL: {settings.DATABASE_URL}")
            if "<user>" in settings.DATABASE_URL or "<password>" in settings.DATABASE_URL or "<dbname>" in settings.DATABASE_URL:
                logger.error(" -> 원인: 예시 플레이스홀더('<user>', '<password>' 등)가 실제 MySQL 계정 정보로 변경되지 않았습니다.")
                logger.error(" -> 조치 1 (MySQL 사용 시): 실제 계정 정보로 환경 변수를 설정해주세요.")
                logger.error("    예: export DATABASE_URL='mysql+pymysql://root:실제비번@localhost:3306/subway_db?charset=utf8mb4'")
                logger.error(" -> 조치 2 (로컬 테스트 시): 환경 변수를 해제하면 SQLite로 즉시 정상 기동됩니다.")
                logger.error("    예: unset DATABASE_URL")
            logger.error("="*80 + "\n")
        elif "Can't connect to MySQL server" in error_msg or "Connection refused" in error_msg:
            logger.error("\n" + "="*80)
            logger.error(" [DB 연결 실패] MySQL 서버에 연결할 수 없습니다. MySQL 서비스가 실행 중인지 확인해주세요.")
            logger.error("="*80 + "\n")
        raise e
    yield

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="전철 경로 검색 서비스를 위한 데이터 계층 및 관리자 API (역/노선/구간 CRUD, CSV 일괄 등록, 그래프 로딩)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS 설정: 프론트엔드(Vite 개발 서버 등)와 통신 지원
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실제 배포 시 특정 도메인으로 제한 가능
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 라우터 등록
app.include_router(api_v1_router, prefix=settings.API_V1_STR)

@app.get("/", tags=["Health"])
def root():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}
