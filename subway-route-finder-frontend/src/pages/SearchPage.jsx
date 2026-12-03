import React, { useState } from 'react';
import StationInput from '../components/StationInput';
import ModeSelector from '../components/ModeSelector';
import RouteResult from '../components/RouteResult';
import { searchRoute } from '../api/route';

function SearchPage() {
  const [fromStation, setFromStation] = useState('수원');
  const [toStation, setToStation] = useState('사당');
  const [mode, setMode] = useState('min_time');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const handleSwap = () => {
    setFromStation(toStation);
    setToStation(fromStation);
  };

  const handleSearch = async (e) => {
    if (e) e.preventDefault();
    setError(null);
    setLoading(true);
    setResult(null);

    try {
      const data = await searchRoute({
        from: fromStation,
        to: toStation,
        mode,
      });
      setResult(data);
    } catch (err) {
      console.error(err);
      setError(err.message || '경로 검색 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickSelect = (from, to) => {
    setFromStation(from);
    setToStation(to);
  };

  return (
    <div className="search-page-container">
      <header className="search-header">
        <h1 className="main-title">지하철 최적 경로 검색</h1>
        <p className="subtitle">
          출발역과 도착역을 선택하고 최적의 지하철 이동 경로를 찾아보세요.
        </p>
      </header>

      {/* 빠른 테스트용 추천 검색어 */}
      <div className="quick-presets">
        <span className="preset-label">빠른 테스트:</span>
        <button
          type="button"
          className="preset-btn"
          onClick={() => handleQuickSelect('수원', '금정')}
        >
          수원 → 금정 (환승 없음)
        </button>
        <button
          type="button"
          className="preset-btn"
          onClick={() => handleQuickSelect('수원', '사당')}
        >
          수원 → 사당 (환승 있음)
        </button>
      </div>

      <form className="search-form-card" onSubmit={handleSearch}>
        <div className="stations-row">
          <StationInput
            id="from-station"
            label="출발역"
            value={fromStation}
            onChange={setFromStation}
            placeholder="출발역 이름 입력"
          />

          <button
            type="button"
            className="swap-btn"
            onClick={handleSwap}
            title="출발역과 도착역 맞바꾸기"
            aria-label="출발역과 도착역 맞바꾸기"
          >
            ⇄
          </button>

          <StationInput
            id="to-station"
            label="도착역"
            value={toStation}
            onChange={setToStation}
            placeholder="도착역 이름 입력"
          />
        </div>

        <ModeSelector selectedMode={mode} onSelectMode={setMode} />

        <div className="action-row">
          <button
            type="submit"
            className="search-submit-btn"
            disabled={loading}
          >
            {loading ? '경로 탐색 중...' : '경로 검색'}
          </button>
        </div>
      </form>

      {/* 로딩 표시 */}
      {loading && (
        <div className="loading-card" role="status">
          <div className="spinner" />
          <p className="loading-text">최적의 경로를 탐색하고 있습니다...</p>
        </div>
      )}

      {/* 에러 메시지 표시 */}
      {error && (
        <div className="error-alert" role="alert">
          <span className="error-icon">⚠️</span>
          <span className="error-text">{error}</span>
        </div>
      )}

      {/* 결과 표시 */}
      {result && !loading && <RouteResult result={result} />}
    </div>
  );
}

export default SearchPage;
