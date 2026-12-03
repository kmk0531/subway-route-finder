import React, { useState, useEffect, useCallback } from 'react';
import { getStations } from '../api/station';
import {
  getPosts,
  createPost,
  getPostDetail,
  likePost,
  addComment,
  deletePost,
} from '../api/community';

const CATEGORIES = ['전체', '맛집', '꿀팁', '기타'];

const CATEGORY_BADGES = {
  맛집: { label: '🍜 맛집', className: 'badge-food' },
  꿀팁: { label: '💡 꿀팁', className: 'badge-tip' },
  기타: { label: '💬 기타', className: 'badge-etc' },
};

function CommunityPage() {
  const [posts, setPosts] = useState([]);
  const [stations, setStations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // 필터 상태
  const [selectedCategory, setSelectedCategory] = useState('전체');
  const [stationFilter, setStationFilter] = useState('');
  const [searchQuery, setSearchQuery] = useState('');

  // 글쓰기 폼 상태
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    station_name: '',
    category: '맛집',
    author_name: '',
    title: '',
    content: '',
  });
  const [submitting, setSubmitting] = useState(false);

  // 상세 보기 및 댓글 상태 (열려 있는 게시글 ID와 상세 데이터)
  const [expandedPostId, setExpandedPostId] = useState(null);
  const [postDetails, setPostDetails] = useState({});
  const [commentInput, setCommentInput] = useState({ author_name: '', content: '' });

  const fetchPosts = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await getPosts({
        station_name: stationFilter,
        category: selectedCategory,
        query: searchQuery,
      });
      setPosts(data);
    } catch (err) {
      console.error(err);
      setError('게시글을 불러오지 못했습니다. 백엔드 서버(8080 포트)가 실행 중인지 확인해 주세요.');
    } finally {
      setLoading(false);
    }
  }, [stationFilter, selectedCategory, searchQuery]);

  useEffect(() => {
    getStations()
      .then((data) => setStations(data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    fetchPosts();
  }, [fetchPosts]);

  const handleCreatePost = async (e) => {
    e.preventDefault();
    if (!formData.station_name.trim() || !formData.title.trim() || !formData.content.trim() || !formData.author_name.trim()) {
      alert('역 이름, 닉네임, 제목, 내용을 모두 입력해 주세요.');
      return;
    }

    setSubmitting(true);
    try {
      await createPost(formData);
      setFormData({
        station_name: '',
        category: '맛집',
        author_name: '',
        title: '',
        content: '',
      });
      setShowForm(false);
      await fetchPosts();
    } catch (err) {
      const msg = err.response?.data?.detail || '게시글 등록에 실패했습니다. 역 이름을 확인해 주세요.';
      alert(msg);
    } finally {
      setSubmitting(false);
    }
  };

  const handleToggleExpand = async (postId) => {
    if (expandedPostId === postId) {
      setExpandedPostId(null);
      return;
    }
    setExpandedPostId(postId);
    try {
      const detail = await getPostDetail(postId);
      setPostDetails((prev) => ({ ...prev, [postId]: detail }));
    } catch (err) {
      console.error(err);
    }
  };

  const handleLike = async (e, postId) => {
    e.stopPropagation();
    try {
      const updated = await likePost(postId);
      setPosts((prev) =>
        prev.map((p) => (p.id === postId ? { ...p, likes_count: updated.likes_count } : p))
      );
      if (postDetails[postId]) {
        setPostDetails((prev) => ({
          ...prev,
          [postId]: { ...prev[postId], likes_count: updated.likes_count },
        }));
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleAddComment = async (e, postId) => {
    e.preventDefault();
    if (!commentInput.author_name.trim() || !commentInput.content.trim()) {
      alert('닉네임과 댓글 내용을 입력해 주세요.');
      return;
    }
    try {
      await addComment(postId, commentInput);
      setCommentInput({ author_name: '', content: '' });
      const detail = await getPostDetail(postId);
      setPostDetails((prev) => ({ ...prev, [postId]: detail }));
      setPosts((prev) =>
        prev.map((p) => (p.id === postId ? { ...p, comments_count: detail.comments_count } : p))
      );
    } catch (err) {
      alert('댓글 작성에 실패했습니다.');
    }
  };

  const handleDeletePost = async (e, postId) => {
    e.stopPropagation();
    if (!window.confirm('이 게시글을 삭제하시겠습니까?')) return;
    try {
      await deletePost(postId);
      if (expandedPostId === postId) setExpandedPostId(null);
      await fetchPosts();
    } catch (err) {
      alert('게시글 삭제에 실패했습니다.');
    }
  };

  const formatDate = (isoStr) => {
    if (!isoStr) return '';
    const d = new Date(isoStr);
    return `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  };

  return (
    <div className="page-container community-page">
      <div className="community-header">
        <div>
          <h2>역별 커뮤니티 (맛집 · 꿀팁)</h2>
          <p className="page-description">
            전철역 주변 숨은 맛집과 빠른 환승/출구 꿀팁을 공유해 보세요!
          </p>
        </div>
        <button
          type="button"
          className="primary-btn"
          onClick={() => setShowForm((prev) => !prev)}
        >
          {showForm ? '닫기' : '+ 글쓰기'}
        </button>
      </div>

      {/* 글쓰기 폼 */}
      {showForm && (
        <form className="community-form-card" onSubmit={handleCreatePost}>
          <h3>새로운 이야기 공유하기</h3>
          <div className="form-row-2col">
            <div className="form-group">
              <label>역 이름 *</label>
              <input
                type="text"
                list="station-options"
                placeholder="예: 금정, 강남, 홍대입구"
                value={formData.station_name}
                onChange={(e) => setFormData({ ...formData, station_name: e.target.value })}
                required
              />
              <datalist id="station-options">
                {stations.map((s) => (
                  <option key={s.id} value={s.name}>
                    {s.name} ({s.line})
                  </option>
                ))}
              </datalist>
            </div>
            <div className="form-group">
              <label>카테고리 *</label>
              <select
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
              >
                <option value="맛집">🍜 맛집</option>
                <option value="꿀팁">💡 꿀팁</option>
                <option value="기타">💬 기타</option>
              </select>
            </div>
          </div>

          <div className="form-row-2col">
            <div className="form-group">
              <label>작성자 닉네임 *</label>
              <input
                type="text"
                placeholder="예: 지하철고수"
                value={formData.author_name}
                onChange={(e) => setFormData({ ...formData, author_name: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label>제목 *</label>
              <input
                type="text"
                placeholder="예: 5번 출구 앞 줄 서서 먹는 떡볶이"
                value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label>내용 *</label>
            <textarea
              rows={3}
              placeholder="맛집 메뉴 추천이나 환승 꿀팁을 자세히 적어주세요!"
              value={formData.content}
              onChange={(e) => setFormData({ ...formData, content: e.target.value })}
              required
            />
          </div>

          <div className="form-actions">
            <button type="submit" className="primary-btn" disabled={submitting}>
              {submitting ? '등록 중...' : '등록하기'}
            </button>
          </div>
        </form>
      )}

      {/* 필터 & 검색 영역 */}
      <div className="community-filter-bar">
        <div className="category-tabs">
          {CATEGORIES.map((cat) => (
            <button
              key={cat}
              type="button"
              className={`category-tab ${selectedCategory === cat ? 'active' : ''}`}
              onClick={() => setSelectedCategory(cat)}
            >
              {cat === '맛집' ? '🍜 맛집' : cat === '꿀팁' ? '💡 꿀팁' : cat === '기타' ? '💬 기타' : '전체'}
            </button>
          ))}
        </div>

        <div className="filter-inputs">
          <input
            type="text"
            list="station-options"
            placeholder="역 필터 (예: 강남)"
            value={stationFilter}
            onChange={(e) => setStationFilter(e.target.value)}
            className="filter-input-station"
          />
          <input
            type="text"
            placeholder="제목/내용 검색..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="filter-input-query"
          />
        </div>
      </div>

      {/* 에러 또는 로딩 */}
      {error && <div className="error-banner">{error}</div>}
      {loading && <div className="loading-text">게시글을 불러오는 중...</div>}

      {/* 게시글 목록 */}
      {!loading && !error && posts.length === 0 && (
        <div className="empty-state">
          <p>아직 등록된 글이 없습니다. 첫 번째 맛집이나 꿀팁을 공유해 보세요!</p>
        </div>
      )}

      <div className="post-list">
        {posts.map((post) => {
          const badge = CATEGORY_BADGES[post.category] || CATEGORY_BADGES['기타'];
          const isExpanded = expandedPostId === post.id;
          const detail = postDetails[post.id];

          return (
            <div
              key={post.id}
              className={`post-card ${isExpanded ? 'expanded' : ''}`}
              onClick={() => handleToggleExpand(post.id)}
            >
              <div className="post-card-top">
                <div className="post-badges">
                  <span className="station-badge">📍 {post.station_name}역</span>
                  <span className={`category-badge ${badge.className}`}>{badge.label}</span>
                </div>
                <span className="post-date">{formatDate(post.created_at)}</span>
              </div>

              <h3 className="post-title">{post.title}</h3>
              <p className="post-content-preview">{post.content}</p>

              <div className="post-card-footer">
                <span className="post-author">작성자: {post.author_name}</span>
                <div className="post-actions">
                  <button
                    type="button"
                    className="like-btn"
                    onClick={(e) => handleLike(e, post.id)}
                  >
                    ❤️ {post.likes_count}
                  </button>
                  <span className="comment-count">💬 {post.comments_count}</span>
                  <button
                    type="button"
                    className="delete-btn"
                    onClick={(e) => handleDeletePost(e, post.id)}
                  >
                    삭제
                  </button>
                </div>
              </div>

              {/* 펼쳐진 댓글 영역 */}
              {isExpanded && (
                <div className="post-comments-section" onClick={(e) => e.stopPropagation()}>
                  <div className="comments-list">
                    {detail?.comments?.length > 0 ? (
                      detail.comments.map((c) => (
                        <div key={c.id} className="comment-item">
                          <div className="comment-meta">
                            <strong>{c.author_name}</strong>
                            <span>{formatDate(c.created_at)}</span>
                          </div>
                          <p>{c.content}</p>
                        </div>
                      ))
                    ) : (
                      <p className="no-comments">첫 번째 댓글을 남겨보세요!</p>
                    )}
                  </div>

                  <form className="comment-form" onSubmit={(e) => handleAddComment(e, post.id)}>
                    <input
                      type="text"
                      placeholder="닉네임"
                      value={commentInput.author_name}
                      onChange={(e) => setCommentInput({ ...commentInput, author_name: e.target.value })}
                      className="comment-author-input"
                      required
                    />
                    <input
                      type="text"
                      placeholder="댓글 내용을 입력하세요..."
                      value={commentInput.content}
                      onChange={(e) => setCommentInput({ ...commentInput, content: e.target.value })}
                      className="comment-content-input"
                      required
                    />
                    <button type="submit" className="comment-submit-btn">
                      등록
                    </button>
                  </form>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default CommunityPage;
