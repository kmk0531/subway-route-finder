import client from './client.js';

export const USE_MOCK = true;

/**
 * 로그인 API (준비 중)
 */
export async function login({ email, password }) {
  if (USE_MOCK) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    return { token: 'mock-jwt-token', user: { email, name: '테스트사용자' } };
  }
  const response = await client.post('/auth/login', { email, password });
  return response.data;
}

/**
 * 회원가입 API (준비 중)
 */
export async function register({ email, password, name }) {
  if (USE_MOCK) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    return { success: true };
  }
  const response = await client.post('/auth/register', { email, password, name });
  return response.data;
}
