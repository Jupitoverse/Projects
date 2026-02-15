export function Layout({ user, logout, view, setView, canOps, canRater, canReviewer, children }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="sidebar-logo">
          <span className="sidebar-logo-icon">◇</span>
          <span>Annotation Demo</span>
        </div>
        <nav className="sidebar-nav">
          {canOps && (
            <button
              type="button"
              className={`nav-link ${view === 'dashboard' ? 'active' : ''}`}
              onClick={() => setView('dashboard')}
            >
              <span className="nav-icon">▣</span>
              <span>Dashboard</span>
            </button>
          )}
          {canRater && (
            <button
              type="button"
              className={`nav-link ${view === 'rater' ? 'active' : ''}`}
              onClick={() => setView('rater')}
            >
              <span className="nav-icon">☰</span>
              <span>My Queue</span>
            </button>
          )}
          {canReviewer && (
            <button
              type="button"
              className={`nav-link ${view === 'reviewer' ? 'active' : ''}`}
              onClick={() => setView('reviewer')}
            >
              <span className="nav-icon">✓</span>
              <span>Review Queue</span>
            </button>
          )}
        </nav>
        <div className="sidebar-footer">
          <div className="user-info">
            <span className="user-info-label">Signed in as</span>
            <strong>{user?.email}</strong>
            <span className="user-role-badge">{user?.role}</span>
          </div>
          <button type="button" className="logout-btn" onClick={logout}>
            Log out
          </button>
        </div>
      </aside>
      <main className="main-content">
        {children}
      </main>
    </div>
  )
}
