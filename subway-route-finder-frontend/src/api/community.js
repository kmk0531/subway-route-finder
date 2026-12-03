import client from './client.js';

/**
 * 역별 커뮤니티 게시글 목록 조회 및 필터 검색
 * @param {Object} params
 * @param {string} [params.station_name] - 역 이름
 * @param {string} [params.category] - 카테고리 ('맛집' | '꿀팁' | '기타')
 * @param {string} [params.query] - 검색어
 */
export async function getPosts({ station_name = '', category = '', query = '' } = {}) {
  const params = {};
  if (station_name && station_name.trim()) params.station_name = station_name.trim();
  if (category && category !== '전체') params.category = category;
  if (query && query.trim()) params.query = query.trim();

  const response = await client.get('/posts', { params });
  return response.data;
}

/**
 * 새 맛집/꿀팁 게시글 등록
 */
export async function createPost({ station_name, category, title, content, author_name }) {
  const response = await client.post('/posts', {
    station_name,
    category,
    title,
    content,
    author_name,
  });
  return response.data;
}

/**
 * 게시글 상세 및 댓글 목록 조회
 */
export async function getPostDetail(postId) {
  const response = await client.get(`/posts/${postId}`);
  return response.data;
}

/**
 * 게시글 삭제
 */
export async function deletePost(postId) {
  const response = await client.delete(`/posts/${postId}`);
  return response.data;
}

/**
 * 게시글 좋아요 (+1)
 */
export async function likePost(postId) {
  const response = await client.post(`/posts/${postId}/like`);
  return response.data;
}

/**
 * 댓글 작성
 */
export async function addComment(postId, { author_name, content }) {
  const response = await client.post(`/posts/${postId}/comments`, {
    author_name,
    content,
  });
  return response.data;
}
