import React from 'react';
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import SearchPage from './pages/SearchPage';
import LoginPage from './pages/LoginPage';
import FavoritesPage from './pages/FavoritesPage';
import HistoryPage from './pages/HistoryPage';
import AdminPage from './pages/AdminPage';
import CommunityPage from './pages/CommunityPage';

function App() {
  return (
    <BrowserRouter>
      <div className="app-layout">
        <header className="app-navbar">
          <div className="nav-container">
            <NavLink to="/" className="brand-logo">
              <span className="logo-icon">🚇</span>
              <span className="logo-text">MetroRoute</span>
            </NavLink>

            <nav className="nav-menu">
              <NavLink
                to="/"
                end
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                경로 검색
              </NavLink>
              <NavLink
                to="/favorites"
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                즐겨찾기
              </NavLink>
              <NavLink
                to="/history"
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                검색 기록
              </NavLink>
              <NavLink
                to="/community"
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                커뮤니티
              </NavLink>
              <NavLink
                to="/admin"
                className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              >
                관리자
              </NavLink>
            </nav>

            <div className="nav-auth">
              <NavLink
                to="/login"
                className={({ isActive }) => `login-btn ${isActive ? 'active' : ''}`}
              >
                로그인
              </NavLink>
            </div>
          </div>
        </header>

        <main className="app-main-content">
          <Routes>
            <Route path="/" element={<SearchPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/favorites" element={<FavoritesPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/community" element={<CommunityPage />} />
            <Route path="/admin" element={<AdminPage />} />
          </Routes>
        </main>

        <footer className="app-footer">
          <p>© 2026 MetroRoute - 지하철 경로 검색 서비스 (프론트엔드 프로토타입)</p>
        </footer>
      </div>
    </BrowserRouter>
  );
}

export default App;
