import client from './client.js';

export const USE_MOCK = true;

/**
 * 즐겨찾기 목록 조회 API (준비 중)
 */
export async function getFavorites() {
  if (USE_MOCK) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    return [];
  }
  const response = await client.get('/favorites');
  return response.data;
}

/**
 * 검색 기록 조회 API (준비 중)
 */
export async function getSearchHistory() {
  if (USE_MOCK) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    return [];
  }
  const response = await client.get('/history');
  return response.data;
}
