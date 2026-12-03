import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 테스트용 SQLite 메모리 DB 설정 (StaticPool 사용하여 커넥션 간 메모리 DB 공유)
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.database import Base, get_db
from app.main import app
from app.services.graph_service import load_subway_graph
from app.core.security import create_access_token

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def admin_token():
    return create_access_token(subject="admin", role="admin")

@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}

# 1. 인증 및 권한 검사 테스트
def test_admin_auth_required(client):
    # 토큰 없이 관리자 API 호출 시 401 Unauthorized
    resp = client.post("/api/stations", json={"name": "테스트역"})
    assert resp.status_code == 401

    # 일반 사용자(role="user") 토큰으로 호출 시 403 Forbidden
    user_token = create_access_token(subject="user", role="user")
    resp = client.post(
        "/api/stations",
        json={"name": "테스트역"},
        headers={"Authorization": f"Bearer {user_token}"}
    )
    assert resp.status_code == 403

def test_login_success(client):
    resp = client.post("/api/auth/login", json={"username": "admin", "password": "admin1234"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

# 2. 노선 CRUD 테스트
def test_line_crud(client, admin_headers):
    # 등록
    resp = client.post("/api/lines", json={"name": "1호선"}, headers=admin_headers)
    assert resp.status_code == 201
    line_id = resp.json()["id"]
    assert resp.json()["name"] == "1호선"

    # 목록 조회
    resp = client.get("/api/lines")
    assert resp.status_code == 200
    assert len(resp.json()) == 1

    # 수정
    resp = client.put(f"/api/lines/{line_id}", json={"name": "1호선(경부선)"}, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "1호선(경부선)"

    # 삭제
    resp = client.delete(f"/api/lines/{line_id}", headers=admin_headers)
    assert resp.status_code == 200
    assert len(client.get("/api/lines").json()) == 0

# 3. 역 CRUD 및 검색 테스트
def test_station_crud_and_search(client, admin_headers):
    # 노선 등록
    l1 = client.post("/api/lines", json={"name": "1호선"}, headers=admin_headers).json()
    l4 = client.post("/api/lines", json={"name": "4호선"}, headers=admin_headers).json()

    # 환승역(금정) 등록 (1호선, 4호선 동시 연결)
    resp = client.post(
        "/api/stations",
        json={"name": "금정", "line_ids": [l1["id"], l4["id"]]},
        headers=admin_headers
    )
    assert resp.status_code == 201
    station_data = resp.json()
    assert station_data["name"] == "금정"
    assert station_data["line"] == "1호선, 4호선"
    assert set(station_data["lines"]) == {"1호선", "4호선"}

    # 일반 역(수원) 등록
    client.post("/api/stations", json={"name": "수원", "line_ids": [l1["id"]]}, headers=admin_headers)

    # 전체 역 목록 조회 (공개 API, 프론트 포맷 호환)
    resp = client.get("/api/stations")
    assert resp.status_code == 200
    stations = resp.json()
    assert len(stations) == 2

    # 이름 검색 (query=금정)
    resp = client.get("/api/stations?query=금정")
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 1
    assert results[0]["name"] == "금정"

    # 노선 검색 (query=4호선)
    resp = client.get("/api/stations?query=4호선")
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["name"] == "금정"

# 4. 구간 CRUD 테스트 (방안 A: 단방향 저장)
def test_section_crud(client, admin_headers):
    l1 = client.post("/api/lines", json={"name": "1호선"}, headers=admin_headers).json()
    s1 = client.post("/api/stations", json={"name": "수원"}, headers=admin_headers).json()
    s2 = client.post("/api/stations", json={"name": "화서"}, headers=admin_headers).json()

    # 구간 생성
    resp = client.post(
        "/api/sections",
        json={
            "line_id": l1["id"],
            "from_station_id": s1["id"],
            "to_station_id": s2["id"],
            "duration_minutes": 3
        },
        headers=admin_headers
    )
    assert resp.status_code == 201
    sec_id = resp.json()["id"]
    assert resp.json()["duration_minutes"] == 3
    assert resp.json()["from_station_name"] == "수원"
    assert resp.json()["to_station_name"] == "화서"

    # 구간 수정
    resp = client.put(f"/api/sections/{sec_id}", json={"duration_minutes": 4}, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["duration_minutes"] == 4

    # 목록 조회
    resp = client.get("/api/sections")
    assert resp.status_code == 200
    assert len(resp.json()) == 1

# 5. 샘플 CSV 등록 및 완료 기준 1, 3 테스트 (역 8개, 노선 2개, 환승역 1개)
def test_sample_csv_upload_and_graph(client, admin_headers):
    sample_csv_path = os.path.join(os.path.dirname(__file__), "..", "sample_subway.csv")
    with open(sample_csv_path, "rb") as f:
        resp = client.post(
            "/api/admin/upload-csv",
            files={"file": ("sample_subway.csv", f, "text/csv")},
            headers=admin_headers
        )

    assert resp.status_code == 200
    result = resp.json()
    assert result["total_rows"] == 7
    assert result["success_count"] == 7
    assert result["failed_count"] == 0
    assert len(result["errors"]) == 0

    # 완료 기준 1 검증: 역 8개, 노선 2개, 환승역 1개
    stations_resp = client.get("/api/stations")
    stations = stations_resp.json()
    assert len(stations) == 8

    lines_resp = client.get("/api/lines")
    lines = lines_resp.json()
    assert len(lines) == 2

    # 환승역(금정) 검증
    geumjeong = next(s for s in stations if s["name"] == "금정")
    assert set(geumjeong["lines"]) == {"1호선", "4호선"}
    assert "1호선" in geumjeong["line"] and "4호선" in geumjeong["line"]

    # 완료 기준 3 검증: 그래프 로딩 함수 (양방향 인접 리스트)
    db = TestingSessionLocal()
    graph = load_subway_graph(db)
    db.close()

    assert "nodes" in graph
    assert "adjacency_list" in graph
    assert len(graph["nodes"]) == 8

    # 양방향 인접 확인: 수원 -> 화서 (3분), 화서 -> 수원 (3분)
    suwon_edges = graph["adjacency_list"]["수원"]
    assert any(e["to"] == "화서" and e["duration"] == 3 and e["line"] == "1호선" for e in suwon_edges)

    hwaseo_edges = graph["adjacency_list"]["화서"]
    assert any(e["to"] == "수원" and e["duration"] == 3 for e in hwaseo_edges)
    assert any(e["to"] == "군포" and e["duration"] == 4 for e in hwaseo_edges)

    # 환승역 금정: 1호선 군포와 4호선 범계가 모두 인접 리스트에 연결되어 있는지 확인
    geumjeong_edges = graph["adjacency_list"]["금정"]
    assert any(e["to"] == "군포" and e["line"] == "1호선" for e in geumjeong_edges)
    assert any(e["to"] == "범계" and e["line"] == "4호선" for e in geumjeong_edges)

# 6. 완료 기준 2 테스트: 잘못된 행이 섞인 CSV 처리
def test_sample_with_errors_csv(client, admin_headers):
    errors_csv_path = os.path.join(os.path.dirname(__file__), "..", "sample_with_errors.csv")
    with open(errors_csv_path, "rb") as f:
        resp = client.post(
            "/api/admin/upload-csv",
            files={"file": ("sample_with_errors.csv", f, "text/csv")},
            headers=admin_headers
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["total_rows"] == 7
    assert data["success_count"] == 2
    assert data["failed_count"] == 5
    assert len(data["errors"]) == 5

    # 각 오류 행의 번호와 사유가 보고되었는지 확인
    error_rows = [err["row_number"] for err in data["errors"]]
    assert 3 in error_rows  # 노선 누락
    assert 4 in error_rows  # 출발역과 도착역 동일
    assert 5 in error_rows  # 음수 소요시간
    assert 7 in error_rows  # 숫자가 아닌 소요시간
    assert 8 in error_rows  # 컬럼 부족

    # 정상 행 2개는 DB에 등록되어 있어야 함
    stations = client.get("/api/stations").json()
    station_names = [s["name"] for s in stations]
    assert "수원" in station_names
    assert "화서" in station_names
    assert "범계" in station_names
    assert "평촌" in station_names

# 7. 경로 탐색 알고리즘 API 테스트 (/api/routes)
def test_route_search_api(client, admin_headers):
    # 샘플 CSV 업로드
    sample_csv_path = os.path.join(os.path.dirname(__file__), "..", "sample_subway.csv")
    with open(sample_csv_path, "rb") as f:
        client.post(
            "/api/admin/upload-csv",
            files={"file": ("sample_subway.csv", f, "text/csv")},
            headers=admin_headers
        )

    # 1) 비환승 직통 경로 (수원 -> 군포)
    resp = client.get("/api/routes?from=수원&to=군포&mode=min_time")
    assert resp.status_code == 200
    route = resp.json()
    assert route["totalTime"] == 7  # 수원->화서(3) + 화서->군포(4) = 7분
    assert len(route["transfers"]) == 0
    assert route["path"][0]["station"] == "수원"
    assert route["path"][-1]["station"] == "군포"

    # 2) 환승 경로 (수원 -> 범계, 금정에서 1호선 -> 4호선 환승)
    resp = client.get("/api/routes?from=수원&to=범계&mode=min_time")
    assert resp.status_code == 200
    route = resp.json()
    assert route["totalTime"] == 13  # 3 + 4 + 2 + 4 = 13분
    assert len(route["transfers"]) == 1
    assert route["transfers"][0]["station"] == "금정"
    assert route["transfers"][0]["from"] == "1호선"
    assert route["transfers"][0]["to"] == "4호선"

    # 3) 환승 5분 가산 모드 (min_time_transfer)
    resp_transfer = client.get("/api/routes?from=수원&to=범계&mode=min_time_transfer")
    assert resp_transfer.status_code == 200
    route_transfer = resp_transfer.json()
    # 13분 + 환승 5분 = 18분
    assert route_transfer["totalTime"] == 18

    # 4) 동일 역 에러 검증
    err_resp = client.get("/api/routes?from=수원&to=수원")
    assert err_resp.status_code == 400

    # 5) 존재하지 않는 역 에러 검증
    not_found = client.get("/api/routes?from=없는역&to=수원")
    assert not_found.status_code == 404

# 8. 역별 커뮤니티 (맛집/꿀팁) API 테스트
def test_community_posts_and_comments(client, admin_headers):
    # 역 등록
    client.post("/api/stations", json={"name": "금정"}, headers=admin_headers)
    client.post("/api/stations", json={"name": "수원"}, headers=admin_headers)

    # 1) 맛집 게시글 등록 (역 이름으로 등록)
    post1 = client.post("/api/posts", json={
        "station_name": "금정",
        "category": "맛집",
        "title": "금정역 5번 출구 떡볶이 맛집",
        "content": "여기 진짜 맛있고 줄 서서 먹어요!",
        "author_name": "지하철러"
    })
    assert post1.status_code == 201
    p1_id = post1.json()["id"]
    assert post1.json()["station_name"] == "금정"
    assert post1.json()["category"] == "맛집"

    # 2) 꿀팁 게시글 등록
    client.post("/api/posts", json={
        "station_name": "수원",
        "category": "꿀팁",
        "title": "수원역 환승 빠른 칸",
        "content": "4-2번 칸에서 타면 바로 계단 앞입니다.",
        "author_name": "출퇴근고수"
    })

    # 3) 카테고리/역 필터링 조회
    resp_food = client.get("/api/posts?category=맛집")
    assert resp_food.status_code == 200
    assert len(resp_food.json()) == 1
    assert resp_food.json()[0]["station_name"] == "금정"

    resp_suwon = client.get("/api/posts?station_name=수원")
    assert resp_suwon.status_code == 200
    assert len(resp_suwon.json()) == 1

    # 4) 좋아요 +1
    like_resp = client.post(f"/api/posts/{p1_id}/like")
    assert like_resp.status_code == 200
    assert like_resp.json()["likes_count"] == 1

    # 5) 댓글 달기 및 상세 조회
    c_resp = client.post(f"/api/posts/{p1_id}/comments", json={
        "author_name": "맛집탐방",
        "content": "저도 가봤는데 최고에요!"
    })
    assert c_resp.status_code == 201

    detail = client.get(f"/api/posts/{p1_id}").json()
    assert detail["comments_count"] == 1
    assert detail["comments"][0]["content"] == "저도 가봤는데 최고에요!"


