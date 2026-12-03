import os
from pydantic import BaseModel

# .env 파일이 존재하면 자동으로 환경 변수에 로드
_env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(_env_path):
    with open(_env_path, "r", encoding="utf-8") as _f:
        for _line in _f:
            _line = _line.strip()
            if _line and not _line.startswith("#") and "=" in _line:
                _k, _v = _line.split("=", 1)
                _k = _k.strip()
                _v = _v.strip().strip("'\"")
                if _k not in os.environ:
                    os.environ[_k] = _v

def _resolve_database_url() -> str:
    url = os.getenv("DATABASE_URL") or os.getenv("MYSQL_URL") or "sqlite:///./subway.db"
    # Railway 등 클라우드 환경의 mysql:// 스킴을 pymysql 드라이버용으로 자동 변환
    if url.startswith("mysql://"):
        url = url.replace("mysql://", "mysql+pymysql://", 1)
    return url

class Settings(BaseModel):
    PROJECT_NAME: str = "Subway Route Finder - Admin & Data Backend"
    API_V1_STR: str = "/api"
    
    # DB URL: .env 또는 환경 변수, 기본값은 로컬 SQLite
    DATABASE_URL: str = _resolve_database_url()
    
    # JWT 인증 설정
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "subway-admin-super-secret-key-change-in-prod-1234567890")
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24시간
    
    # 초기 관리자 계정 정보 (기본 제공)
    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin1234")

settings = Settings()
