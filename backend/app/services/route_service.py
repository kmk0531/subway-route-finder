import heapq
from typing import Dict, List, Tuple, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.services.graph_service import load_subway_graph
from app.schemas.route import PathNode, TransferNode, RouteResponse

def search_route(
    db: Session,
    from_station: str,
    to_station: str,
    mode: str = "min_time"
) -> RouteResponse:
    """
    출발역과 도착역 사이의 최단 경로를 탐색합니다.
    - mode:
      * 'min_time': 최소 소요 시간 기준 (다익스트라)
      * 'min_stops': 최소 정거장 수 기준 (정거장당 가중치 1)
      * 'min_time_transfer': 환승 시 5분 페널티 가산 최소 시간 (다익스트라)
    """
    from_station = from_station.strip()
    to_station = to_station.strip()

    if not from_station or not to_station:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="출발역과 도착역을 모두 입력해주세요."
        )

    if from_station == to_station:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="출발역과 도착역이 같습니다. 서로 다른 역을 입력해주세요."
        )

    graph_data = load_subway_graph(db)
    nodes = graph_data["nodes"]
    adj = graph_data["adjacency_list"]

    if from_station not in nodes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"출발역 '{from_station}'을 찾을 수 없습니다."
        )

    if to_station not in nodes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"도착역 '{to_station}'을 찾을 수 없습니다."
        )

    # 출발역에서 탑승 가능한 노선 목록
    start_lines = nodes[from_station].get("lines", [])
    if not start_lines:
        start_lines = list({edge["line"] for edge in adj.get(from_station, [])})

    if not start_lines:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"출발역 '{from_station}'에 연결된 노선 정보가 없습니다."
        )

    # 우선순위 큐(Min-Heap)
    # 원소: (metric_cost, actual_time, stops_count, curr_station, curr_line)
    pq = []
    best_cost: Dict[Tuple[str, str], float] = {}
    prev: Dict[Tuple[str, str], Optional[Tuple[str, str, int, bool]]] = {}
    # prev[(station, line)] = (prev_station, prev_line, edge_duration, is_transfer)

    for line in start_lines:
        state = (from_station, line)
        best_cost[state] = 0
        prev[state] = None
        # 비용 0, 소요시간 0, 정거장 수 1
        heapq.heappush(pq, (0, 0, 1, from_station, line))

    reached_state = None

    while pq:
        cost, cur_time, stops, cur_st, cur_line = heapq.heappop(pq)

        if cost > best_cost.get((cur_st, cur_line), float("inf")):
            continue

        # 도착역 도달 확인
        if cur_st == to_station:
            reached_state = (cur_st, cur_line)
            break

        # 1. 동일 역 내에서 타 노선으로 환승하는 상태 전이
        st_lines = nodes[cur_st].get("lines", [])
        for other_line in st_lines:
            if other_line != cur_line:
                transfer_penalty = 5 if mode == "min_time_transfer" else 0
                # min_stops 모드에서는 환승 자체는 정거장 이동이 아니므로 추가 비용 0
                step_cost = transfer_penalty if mode != "min_stops" else 0
                next_cost = cost + step_cost
                next_state = (cur_st, other_line)

                if next_cost < best_cost.get(next_state, float("inf")):
                    best_cost[next_state] = next_cost
                    prev[next_state] = (cur_st, cur_line, 0, True)
                    heapq.heappush(pq, (next_cost, cur_time + transfer_penalty, stops + 1, cur_st, other_line))

        # 2. 동일 노선의 인접 역으로 이동
        for edge in adj.get(cur_st, []):
            next_st = edge["to"]
            edge_line = edge["line"]
            duration = edge["duration"]

            if edge_line == cur_line:
                step_cost = 1 if mode == "min_stops" else duration
                next_cost = cost + step_cost
                next_state = (next_st, edge_line)

                if next_cost < best_cost.get(next_state, float("inf")):
                    best_cost[next_state] = next_cost
                    prev[next_state] = (cur_st, cur_line, duration, False)
                    heapq.heappush(pq, (next_cost, cur_time + duration, stops + 1, next_st, edge_line))

    if not reached_state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"'{from_station}'에서 '{to_station}'(으)로 가는 경로를 찾을 수 없습니다."
        )

    # 경로 및 환승 정보 역추적 복원
    curr = reached_state
    trace = []
    transfers: List[TransferNode] = []
    pure_travel_time = 0

    while curr:
        trace.append(curr)
        p = prev.get(curr)
        if not p:
            break
        prev_st, prev_line, dur, is_trans = p
        if is_trans:
            transfers.append(TransferNode(station=curr[0], from_line=prev_line, to_line=curr[1]))
        pure_travel_time += dur
        curr = (prev_st, prev_line)

    trace.reverse()
    transfers.reverse()

    path_nodes = [PathNode(station=st, line=ln) for st, ln in trace]

    # 총 소요 시간 (min_time_transfer 모드에서는 환승 1회당 5분 가산)
    if mode == "min_time_transfer":
        total_time = pure_travel_time + (len(transfers) * 5)
    else:
        total_time = pure_travel_time

    return RouteResponse(
        totalTime=total_time,
        totalStops=len(path_nodes),
        path=path_nodes,
        transfers=transfers
    )
