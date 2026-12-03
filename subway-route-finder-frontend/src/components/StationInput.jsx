import React, { useState, useEffect, useRef } from 'react';
import { getStations } from '../api/station';

function StationInput({ id, label, value, onChange, placeholder = '역 이름을 입력하세요' }) {
  const [suggestions, setSuggestions] = useState([]);
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef(null);

  useEffect(() => {
    let isCancelled = false;

    if (!value || value.trim().length === 0) {
      setSuggestions([]);
      return;
    }

    getStations(value.trim())
      .then((data) => {
        if (!isCancelled) {
          setSuggestions(data || []);
        }
      })
      .catch((err) => {
        console.error('역 목록 조회 에러:', err);
      });

    return () => {
      isCancelled = true;
    };
  }, [value]);

  // 외부 클릭 시 자동완성 목록 닫기
  useEffect(() => {
    function handleClickOutside(event) {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    }

    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);

  const handleSelect = (stationName) => {
    onChange(stationName);
    setIsOpen(false);
  };

  return (
    <div className="station-input-container" ref={containerRef}>
      <label htmlFor={id} className="input-label">
        {label}
      </label>
      <div className="input-wrapper">
        <input
          id={id}
          type="text"
          className="station-input"
          value={value}
          onChange={(e) => {
            onChange(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => {
            if (value && suggestions.length > 0) {
              setIsOpen(true);
            }
          }}
          placeholder={placeholder}
          autoComplete="off"
        />
        {value && (
          <button
            type="button"
            className="clear-btn"
            onClick={() => {
              onChange('');
              setIsOpen(false);
            }}
            title="지우기"
          >
            ✕
          </button>
        )}
      </div>

      {isOpen && suggestions.length > 0 && (
        <ul className="suggestions-list" role="listbox">
          {suggestions.map((item, index) => {
            const stationName = typeof item === 'string' ? item : item.name;
            const lineName = typeof item === 'object' ? item.line : null;

            return (
              <li
                key={`${stationName}-${index}`}
                className="suggestion-item"
                onMouseDown={() => handleSelect(stationName)}
              >
                <span className="station-name">{stationName}역</span>
                {lineName && <span className="line-badge">{lineName}</span>}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}

export default StationInput;
