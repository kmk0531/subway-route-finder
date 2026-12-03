from typing import Dict, List, Any
from sqlalchemy.orm import Session
from app.models.station import Station, Line, LineStation, Section

def load_subway_graph(db: Session) -> Dict[str, Any]:
    """
    데이터베이스의 역, 노선, 구간 데이터를 읽어 경로 탐색 알고리즘(팀원 B)을 위한 인접 리스트 그래프 구조로 반환합니다.
    (방안 A 채택: DB에 단방향으로 저장된 구간을 양방향 통행 가능한 무방향 간선으로 확장)

    반환 구조 (JSON 직렬화 가능 Dict):
    {
        "nodes": {
            "역이름": {
                "id": 1,
                "name": "수원",
                "lines": ["1호선"]
            }, ...
        },
        "adjacency_list": {
            "역이름": [
                {
                    "to": "화서",
                    "to_id": 2,
                    "line": "1호선",
                    "line_id": 1,
                    "duration": 3
                }, ...
            ], ...
        },
        "nodes_by_id": { ... },
        "adjacency_list_by_id": { ... }
    }
    """
    stations = db.query(Station).all()
    sections = db.query(Section).all()

    nodes: Dict[str, Dict[str, Any]] = {}
    nodes_by_id: Dict[int, Dict[str, Any]] = {}
    adj_by_name: Dict[str, List[Dict[str, Any]]] = {}
    adj_by_id: Dict[int, List[Dict[str, Any]]] = {}

    # 1. 모든 역 노드 초기화
    for st in stations:
        lines = [ls.line.name for ls in st.line_stations if ls.line]
        lines.sort()
        node_info = {
            "id": st.id,
            "name": st.name,
            "lines": lines
        }
        nodes[st.name] = node_info
        nodes_by_id[st.id] = node_info
        adj_by_name[st.name] = []
        adj_by_id[st.id] = []

    # 2. 구간(간선) 양방향 인접 리스트 생성 (중복 방지 세트 관리)
    seen_edges = set()

    for sec in sections:
        from_st = sec.from_station
        to_st = sec.to_station
        line = sec.line

        if not from_st or not to_st or not line:
            continue

        # 순방향: from_st -> to_st
        f_to_t_key = (from_st.id, to_st.id, line.id)
        if f_to_t_key not in seen_edges:
            seen_edges.add(f_to_t_key)
            edge_f2t = {
                "to": to_st.name,
                "to_id": to_st.id,
                "line": line.name,
                "line_id": line.id,
                "duration": sec.duration_minutes
            }
            adj_by_name[from_st.name].append(edge_f2t)
            adj_by_id[from_st.id].append(edge_f2t)

        # 역방향 (방안 A - 양방향 통행 확장): to_st -> from_st
        t_to_f_key = (to_st.id, from_st.id, line.id)
        if t_to_f_key not in seen_edges:
            seen_edges.add(t_to_f_key)
            edge_t2f = {
                "to": from_st.name,
                "to_id": from_st.id,
                "line": line.name,
                "line_id": line.id,
                "duration": sec.duration_minutes
            }
            adj_by_name[to_st.name].append(edge_t2f)
            adj_by_id[to_st.id].append(edge_t2f)

    return {
        "nodes": nodes,
        "adjacency_list": adj_by_name,
        "nodes_by_id": nodes_by_id,
        "adjacency_list_by_id": adj_by_id
    }

