from fastapi import APIRouter, HTTPException, status
from app.config import settings
from app.schemas.auth import LoginRequest, Token
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/login", response_model=Token, summary="관리자 로그인 및 JWT 토큰 발급")
def login(request: LoginRequest):
    """
    관리자 계정으로 로그인하여 JWT Access Token을 발급받습니다.
    (기본 계정: admin / admin1234)
    """
    if request.username == settings.ADMIN_USERNAME and request.password == settings.ADMIN_PASSWORD:
        access_token = create_access_token(
            subject=request.username,
            role="admin"
        )
        return Token(access_token=access_token, token_type="bearer")
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="아이디 또는 비밀번호가 올바르지 않습니다."
    )

