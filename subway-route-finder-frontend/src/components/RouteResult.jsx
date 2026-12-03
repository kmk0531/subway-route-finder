import React from 'react';

/**
 * path 배열을 노선(line)별 연속 구간으로 그룹화
 */
function groupPathByLine(path = []) {
  if (!path || path.length === 0) return [];

  const segments = [];
  let currentSegment = {
    line: path[0].line,
    stations: [path[0].station],
  };

  for (let i = 1; i < path.length; i++) {
    const item = path[i];
    if (item.line === currentSegment.line) {
      currentSegment.stations.push(item.station);
    } else {
      segments.push(currentSegment);
      currentSegment = {
        line: item.line,
        stations: [item.station],
      };
    }
  }
  segments.push(currentSegment);
  return segments;
}

// 노선별 대표 색상 (CSS 클래스 또는 인라인 스타일 매핑용)
function getLineColor(line) {
  if (!line) return '#6b7280';
  if (line.includes('1호선')) return '#0052A4';
  if (line.includes('2호선')) return '#00A84D';
  if (line.includes('3호선')) return '#EF7C1C';
  if (line.includes('4호선')) return '#00A5DE';
  if (line.includes('5호선')) return '#996CAC';
  if (line.includes('6호선')) return '#CD7C2F';
  if (line.includes('7호선')) return '#747F00';
  if (line.includes('8호선')) return '#E6186C';
  if (line.includes('9호선')) return '#BB8336';
  if (line.includes('신분당')) return '#D4003B';
  return '#2563EB';
}

function RouteResult({ result }) {
  if (!result) return null;

  const { totalTime, totalStops, path = [], transfers = [] } = result;
  const segments = groupPathByLine(path);
  const hasTransfers = transfers.length > 0;

  return (
    <div className="route-result-card">
      <div className="result-header">
        <h3 className="result-title">경로 탐색 결과</h3>
        <div className="summary-stats">
          <div className="stat-item">
            <span className="stat-label">총 소요 시간</span>
            <span className="stat-value highlight">{totalTime}분</span>
          </div>
          <div className="stat-divider" />
          <div className="stat-item">
            <span className="stat-label">정거장 수</span>
            <span className="stat-value">{totalStops}개 역</span>
          </div>
          <div className="stat-divider" />
          <div className="stat-item">
            <span className="stat-label">환승</span>
            <span className="stat-value">
              {hasTransfers ? `${transfers.length}회 환승` : '환승 없음'}
            </span>
          </div>
        </div>
      </div>

      {/* 환승 정보 안내 섹션 */}
      {hasTransfers ? (
        <div className="transfers-section">
          <h4 className="section-subtitle">환승 정보</h4>
          <div className="transfer-list">
            {transfers.map((t, idx) => (
              <div key={idx} className="transfer-card">
                <span className="transfer-station-badge">{t.station}역</span>
                <span className="transfer-arrow">환승:</span>
                <span
                  className="line-tag"
                  style={{ backgroundColor: getLineColor(t.from) }}
                >
                  {t.from}
                </span>
                <span className="arrow-icon">→</span>
                <span
                  className="line-tag"
                  style={{ backgroundColor: getLineColor(t.to) }}
                >
                  {t.to}
                </span>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="no-transfer-banner">
          <span className="check-icon">✓</span> 환승 없이 한 번에 이동 가능한 직통 경로입니다.
        </div>
      )}

      {/* 노선별 구간 묶음 안내 */}
      <div className="segments-section">
        <h4 className="section-subtitle">노선별 이동 구간</h4>
        <div className="segments-list">
          {segments.map((seg, sIdx) => {
            const lineColor = getLineColor(seg.line);
            const firstStation = seg.stations[0];
            const lastStation = seg.stations[seg.stations.length - 1];

            return (
              <div key={sIdx} className="segment-card">
                <div className="segment-header">
                  <span
                    className="line-tag large"
                    style={{ backgroundColor: lineColor }}
                  >
                    {seg.line}
                  </span>
                  <span className="segment-summary-text">
                    {firstStation}역 → {lastStation}역
                    <span className="segment-count"> ({seg.stations.length}개 역)</span>
                  </span>
                </div>

                <div className="segment-path-view">
                  <div className="path-line-bar" style={{ backgroundColor: lineColor }} />
                  <div className="station-pills">
                    {seg.stations.map((st, stIdx) => {
                      const isFirst = stIdx === 0;
                      const isLast = stIdx === seg.stations.length - 1;
                      const isKeyStation = isFirst || isLast;

                      return (
                        <div
                          key={stIdx}
                          className={`station-pill ${isKeyStation ? 'key-station' : ''}`}
                        >
                          <span
                            className="station-dot"
                            style={{ borderColor: lineColor }}
                          />
                          <span className="station-pill-name">{st}</span>
                          {stIdx < seg.stations.length - 1 && (
                            <span className="pill-arrow">›</span>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 전체 정차역 상세 목록 */}
      <div className="all-stations-section">
        <h4 className="section-subtitle">전체 정차역 순서 ({path.length}개 정차)</h4>
        <ol className="stations-stepper">
          {path.map((item, idx) => {
            const lineColor = getLineColor(item.line);
            const isFirst = idx === 0;
            const isLast = idx === path.length - 1;

            return (
              <li key={idx} className="stepper-item">
                <div
                  className="stepper-circle"
                  style={{
                    backgroundColor: isFirst || isLast ? lineColor : '#ffffff',
                    borderColor: lineColor,
                  }}
                >
                  <span
                    className="stepper-number"
                    style={{ color: isFirst || isLast ? '#ffffff' : lineColor }}
                  >
                    {idx + 1}
                  </span>
                </div>
                <div className="stepper-content">
                  <span className="stepper-station">{item.station}역</span>
                  <span
                    className="stepper-line"
                    style={{ backgroundColor: lineColor }}
                  >
                    {item.line}
                  </span>
                </div>
              </li>
            );
          })}
        </ol>
      </div>
    </div>
  );
}

export default RouteResult;
