import React from 'react';

const MODES = [
  {
    id: 'min_time',
    label: '최단 시간',
    description: '가장 빠르게 도착하는 경로',
  },
  {
    id: 'min_stops',
    label: '최소 정거장',
    description: '정차역이 가장 적은 경로',
  },
  {
    id: 'min_time_transfer',
    label: '환승 고려 최단 시간',
    description: '환승 5분 가산 최단 시간',
  },
];

function ModeSelector({ selectedMode, onSelectMode }) {
  return (
    <div className="mode-selector">
      <span className="selector-title">탐색 기준</span>
      <div className="mode-options" role="radiogroup">
        {MODES.map((mode) => {
          const isSelected = selectedMode === mode.id;
          return (
            <button
              key={mode.id}
              type="button"
              role="radio"
              aria-checked={isSelected}
              className={`mode-btn ${isSelected ? 'active' : ''}`}
              onClick={() => onSelectMode(mode.id)}
            >
              <span className="mode-name">{mode.label}</span>
              <span className="mode-desc">{mode.description}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export default ModeSelector;
