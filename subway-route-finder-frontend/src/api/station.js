import client from './client.js';
import stationsData from '../mock/stations.json';

export const USE_MOCK = false;

/**
 * 전체 역 목록 조회 또는 검색 API
 * @param {string} [query] - 역 이름 검색어
 * @returns {Promise<Array<{ id: number, name: string, line: string }>>}
 */
export async function getStations(query = '') {
  if (USE_MOCK) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    const trimmed = query.trim();
    if (!trimmed) {
      return stationsData;
    }
    return stationsData.filter((station) =>
      station.name.includes(trimmed) || (station.line && station.line.includes(trimmed))
    );
  }

  const response = await client.get('/stations', {
    params: { query },
  });
  return response.data;
}
