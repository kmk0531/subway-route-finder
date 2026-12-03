import client from './client.js';
import routeWithTransfer from '../mock/routeWithTransfer.json';
import routeNoTransfer from '../mock/routeNoTransfer.json';

export const USE_MOCK = false;

/**
 * 경로 검색 API
 * @param {Object} params
 * @param {string} params.from - 출발역
 * @param {string} params.to - 도착역
 * @param {'min_stops' | 'min_time' | 'min_time_transfer'} params.mode - 경로 탐색 조건
 * @returns {Promise<Object>} 경로 탐색 결과
 */
export async function searchRoute({ from, to, mode = 'min_time' }) {
  if (!from || !to) {
    throw new Error('출발역과 도착역을 모두 입력해주세요.');
  }

  if (from.trim() === to.trim()) {
    throw new Error('출발역과 도착역이 같습니다. 서로 다른 역을 입력해주세요.');
  }

  if (USE_MOCK) {
    // 300ms 지연 후 mock JSON 반환
    await new Promise((resolve) => setTimeout(resolve, 300));

    // 도착역이 사당이거나 환승 노선(4호선, 2호선 등)에 해당하면 환승 경로, 아니면 비환승 경로 반환
    const transferStations = ['사당', '강남', '범계', '평촌', '인덕원'];
    const isTransferNeeded = transferStations.includes(to) || transferStations.includes(from);
    const baseResult = isTransferNeeded ? routeWithTransfer : routeNoTransfer;

    // mock 데이터 복사 후 요청 조건에 맞게 출발/도착 역명 및 조건별 시간 가산 반영
    const cloned = JSON.parse(JSON.stringify(baseResult));

    // 첫 역과 마지막 역을 사용자가 입력한 역으로 맞춰주어 자연스러운 결과 제공
    if (cloned.path.length > 0) {
      cloned.path[0].station = from;
      cloned.path[cloned.path.length - 1].station = to;
    }

    // 모드에 따른 예시 소요 시간 조정
    if (mode === 'min_stops') {
      cloned.totalStops = cloned.path.length;
    } else if (mode === 'min_time_transfer') {
      // 환승 시 5분 가산 모드
      cloned.totalTime += (cloned.transfers.length * 5);
    }

    return cloned;
  }

  const response = await client.get('/routes', {
    params: { from, to, mode },
  });
  return response.data;
}
