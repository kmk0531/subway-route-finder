# 전철 경로 검색 서비스 - 데이터 계층 & 관리자 백엔드

FastAPI와 MySQL(및 SQLite 지원) 기반의 전철 데이터 계층 및 관리자 API 서비스입니다.  
역/노선/구간 관리(CRUD), CSV 일괄 등록(오류 행 보고), 프론트엔드 연동용 역 검색 API, 그리고 팀원 B(경로 탐색 알고리즘)를 위한 인접 리스트 그래프 로딩 함수를 제공합니다.

---

## 1. 프로젝트 구조

```
backend/
├── app/
│   ├── api/
│   │   ├── deps.py              # JWT 관리자 권한 검사 및 DB 세션 의존성
│   │   └── v1/
│   │       ├── auth.py          # 관리자 로그인 (/api/auth/login)
│   │       ├── stations.py      # 역 CRUD 및 검색 (/api/stations)
│   │       ├── lines.py         # 노선 CRUD (/api/lines)
│   │       ├── sections.py      # 구간 CRUD (/api/sections)
│   │       └── admin.py         # CSV 일괄 등록 및 그래프 API (/api/admin)
│   ├── core/
│   │   └── security.py          # JWT 생성 및 디코딩 유틸
│   ├── models/
│   │   └── station.py           # Line, Station, LineStation, Section ORM 모델
│   ├── schemas/                 # Pydantic 요청/응답 DTO 스키마
│   ├── services/
│   │   ├── station_service.py   # 역 비즈니스 로직
│   │   ├── line_service.py      # 노선 비즈니스 로직
│   │   ├── section_service.py   # 구간 비즈니스 로직
│   │   ├── csv_service.py       # CSV 파싱 및 오류 행 수집
│   │   └── graph_service.py     # 팀원 B를 위한 그래프 로딩 함수 (load_subway_graph)
│   ├── config.py                # 설정값 (DB URL, JWT Secret 등)
│   ├── database.py              # SQLAlchemy 엔진 및 세션
│   └── main.py                  # FastAPI 메인 앱 및 CORS 설정
├── tests/
│   └── test_backend.py          # API & 그래프 & CSV 일괄 등록 통합 테스트
├── sample_subway.csv            # 샘플 정상 CSV (역 8개, 노선 2개, 환승역 1개)
├── sample_with_errors.csv       # 오류 행이 포함된 샘플 CSV
├── requirements.txt
└── README.md
```

---

## 2. 환경 설정 및 실행 방법

### (1) 의존성 설치
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### (2) 환경 변수 설정
MySQL에 연결하려면 `DATABASE_URL` 환경 변수를 설정합니다. (미설정 시 기본 로컬 `sqlite:///./subway.db` 사용)
```bash
export DATABASE_URL="mysql+pymysql://<user>:<password>@<host>:3306/<dbname>?charset=utf8mb4"
export JWT_SECRET_KEY="your-production-secret-key"
export ADMIN_USERNAME="admin"
export ADMIN_PASSWORD="adminpassword"
```

### (3) 서버 실행
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
- Swagger UI (API 문서): `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### (4) 테스트 실행
```bash
PYTHONPATH=. pytest tests/test_backend.py -v
```

---

## 3. 그래프 로딩 함수 명세 (팀원 B 연계)

경로 탐색 알고리즘 담당자(B)는 아래와 같이 함수를 직접 import하여 사용할 수 있습니다.

### 사용 코드
```python
from app.database import SessionLocal
from app.services.graph_service import load_subway_graph

db = SessionLocal()
try:
    graph = load_subway_graph(db)
finally:
    db.close()
```

### 반환 구조 및 타입
- **방안 A 적용**: DB에는 CSV에 입력된 단방향 구간이 저장되지만, **그래프 로딩 함수에서 양방향 이동 가능한 무방향 간선으로 자동 확장**합니다.
- 탐색 편의를 위해 역 이름 기준(`adjacency_list`) 및 역 ID 기준(`adjacency_list_by_id`)을 모두 제공합니다.

```json
{
  "nodes": {
    "금정": {
      "id": 4,
      "name": "금정",
      "lines": ["1호선", "4호선"]
    },
    "수원": {
      "id": 1,
      "name": "수원",
      "lines": ["1호선"]
    }
  },
  "adjacency_list": {
    "금정": [
      {
        "to": "군포",
        "to_id": 3,
        "line": "1호선",
        "line_id": 1,
        "duration": 2
      },
      {
        "to": "범계",
        "to_id": 5,
        "line": "4호선",
        "line_id": 2,
        "duration": 4
      }
    ],
    "군포": [
      {
        "to": "금정",
        "to_id": 4,
        "line": "1호선",
        "line_id": 1,
        "duration": 2
      }
    ]
  },
  "nodes_by_id": { ... },
  "adjacency_list_by_id": { ... }
}
```

---

## 4. API 명세 및 curl 예시

모든 관리자 API(`POST`, `PUT`, `DELETE`, `/admin/*`)는 `Authorization: Bearer <JWT>` 헤더가 필요합니다.

### 1) 관리자 로그인 (JWT 발급)
- **POST** `/api/auth/login`
- **Request Body**:
```json
{
  "username": "admin",
  "password": "admin1234"
}
```
- **Response (200 OK)**:
```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer"
}
```
- **curl 예시**:
```bash
TOKEN=$(curl -s -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin1234"}' | jq -r .access_token)
echo "JWT Token: $TOKEN"
```

---

### 2) CSV 파일 일괄 등록 API
- **POST** `/api/admin/upload-csv`
- **Header**: `Authorization: Bearer <TOKEN>`
- **Content-Type**: `multipart/form-data`
- **CSV 형식**: `[역 이름, 노선, 다음 역, 소요시간(분)]`
- **동작 방식**: 잘못된 행은 건너뛰지 않고 행 번호와 사유를 모아 반환하며, 정상 행은 DB에 즉시 등록됩니다.
- **curl 예시**:
```bash
curl -X POST "http://localhost:8000/api/admin/upload-csv" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sample_subway.csv"
```
- **Response 예시 (정상 및 오류 행 혼합 시)**:
```json
{
  "total_rows": 7,
  "success_count": 2,
  "failed_count": 5,
  "errors": [
    {
      "row_number": 3,
      "raw_data": "화서,,군포,4",
      "reason": "노선 이름이 비어 있습니다."
    },
    {
      "row_number": 4,
      "raw_data": "군포,1호선,군포,2",
      "reason": "출발역과 도착역이 같습니다."
    },
    {
      "row_number": 5,
      "raw_data": "금정,4호선,범계,-5",
      "reason": "소요시간은 1 이상의 정수여야 합니다."
    }
  ],
  "message": "총 7개 행 중 2건 등록 성공, 5건 실패."
}
```

---

### 3) 전철 최단 경로 검색 API (프론트엔드 연동용)
- **GET** `/api/routes`
- **Query Parameters**:
  - `from`: 출발역 이름 (예: `수원`)
  - `to`: 도착역 이름 (예: `사당`)
  - `mode`: 탐색 모드 (`min_time`: 최소시간, `min_stops`: 최소정거장, `min_time_transfer`: 환승5분가산 최소시간)
- **curl 예시**:
```bash
# 최소 시간 경로 검색
curl -X GET "http://localhost:8000/api/routes?from=수원&to=사당&mode=min_time"

# 환승 5분 가산 모드 검색
curl -X GET "http://localhost:8000/api/routes?from=수원&to=사당&mode=min_time_transfer"
```
- **Response 예시 (프론트엔드 routeWithTransfer.json 완벽 호환)**:
```json
{
  "totalTime": 32,
  "totalStops": 12,
  "path": [
    { "station": "수원", "line": "1호선" },
    { "station": "화서", "line": "1호선" },
    { "station": "군포", "line": "1호선" },
    { "station": "금정", "line": "1호선" },
    { "station": "금정", "line": "4호선" },
    { "station": "범계", "line": "4호선" },
    { "station": "사당", "line": "4호선" }
  ],
  "transfers": [
    { "station": "금정", "from": "1호선", "to": "4호선" }
  ]
}
```

---

### 4) 역 목록 조회 및 이름/노선 검색 (프론트 연동용 공개 API)
- **GET** `/api/stations`
- **Query Parameter**: `query` (선택, 역명 또는 노선명)
- **curl 예시**:
```bash
# 전체 조회
curl -X GET "http://localhost:8000/api/stations"

# 검색
curl -X GET "http://localhost:8000/api/stations?query=금정"
```
- **Response (200 OK)**:
```json
[
  {
    "id": 4,
    "name": "금정",
    "line": "1호선, 4호선",
    "lines": ["1호선", "4호선"],
    "created_at": "2026-11-04T09:30:00Z"
  }
]
```

---

### 4) 관리자 노선 CRUD
- **목록 조회**: `GET /api/lines`
- **등록**: `POST /api/lines`
```bash
curl -X POST "http://localhost:8000/api/lines" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "2호선"}'
```
- **수정**: `PUT /api/lines/1`
```bash
curl -X PUT "http://localhost:8000/api/lines/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "1호선(경부선)"}'
```
- **삭제**: `DELETE /api/lines/1`
```bash
curl -X DELETE "http://localhost:8000/api/lines/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

### 5) 관리자 역 CRUD
- **등록**: `POST /api/stations` (노선 ID 배열 전달 가능)
```bash
curl -X POST "http://localhost:8000/api/stations" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "신도림", "line_ids": [1, 2]}'
```
- **수정**: `PUT /api/stations/1`
```bash
curl -X PUT "http://localhost:8000/api/stations/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "신도림역"}'
```
- **삭제**: `DELETE /api/stations/1`
```bash
curl -X DELETE "http://localhost:8000/api/stations/1" \
  -H "Authorization: Bearer $TOKEN"
```

---

### 6) 관리자 구간 CRUD
- **목록 조회**: `GET /api/sections?line_id=1`
- **등록**: `POST /api/sections`
```bash
curl -X POST "http://localhost:8000/api/sections" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "line_id": 1,
    "from_station_id": 1,
    "to_station_id": 2,
    "duration_minutes": 3
  }'
```
- **수정**: `PUT /api/sections/1`
```bash
curl -X PUT "http://localhost:8000/api/sections/1" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"duration_minutes": 4}'
```
- **삭제**: `DELETE /api/sections/1`
```bash
curl -X DELETE "http://localhost:8000/api/sections/1" \
  -H "Authorization: Bearer $TOKEN"
```

