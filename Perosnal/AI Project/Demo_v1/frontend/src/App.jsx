import { useState, useEffect, useCallback } from 'react'
import { Login } from './components/Login'
import { Dashboard } from './components/Dashboard'
import { RaterQueue } from './components/RaterQueue'
import { ReviewerQueue } from './components/ReviewerQueue'
import { Layout } from './components/Layout'
import { api, setToken, getToken, logout as apiLogout } from './api'

function App() {
  const [user, setUser] = useState(null)
  const [view, setView] = useState('dashboard')

  const loadUser = useCallback(async () => {
    const t = getToken()
    if (!t) return setUser(null)
    try {
      const u = await api('/auth/me')
      setUser(u)
    } catch {
      apiLogout()
      setUser(null)
    }
  }, [])

  useEffect(() => {
    loadUser()
  }, [loadUser])

  const onLogin = (token, u) => {
    setToken(token)
    setUser(u)
  }

  const logout = () => {
    apiLogout()
    setUser(null)
  }

  if (!user) {
    return <Login onLogin={onLogin} />
  }

  const canOps = ['ops', 'admin'].includes(user.role)
  const canRater = ['rater', 'ops', 'admin'].includes(user.role)
  const canReviewer = ['reviewer', 'ops', 'admin'].includes(user.role)

  return (
    <Layout
      user={user}
      logout={logout}
      view={view}
      setView={setView}
      canOps={canOps}
      canRater={canRater}
      canReviewer={canReviewer}
    >
      {view === 'dashboard' && canOps && <Dashboard />}
      {view === 'rater' && canRater && <RaterQueue />}
      {view === 'reviewer' && canReviewer && <ReviewerQueue />}
      {view === 'dashboard' && !canOps && (canRater ? <RaterQueue /> : <ReviewerQueue />)}
    </Layout>
  )
}

export default App
