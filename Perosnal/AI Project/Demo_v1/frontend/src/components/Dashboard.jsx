import { useState, useEffect } from 'react'
import { api } from '../api'

export function Dashboard() {
  const [workspaces, setWorkspaces] = useState([])
  const [projects, setProjects] = useState([])
  const [batches, setBatches] = useState([])
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api('/workspaces'),
      api('/projects'),
      api('/batches'),
      api('/tasks'),
    ])
      .then(([ws, proj, bat, t]) => {
        setWorkspaces(ws)
        setProjects(proj)
        setBatches(bat)
        setTasks(t)
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const byStatus = {}
  tasks.forEach((t) => { byStatus[t.status] = (byStatus[t.status] || 0) + 1 })

  if (loading) return <p className="page-desc">Loading…</p>

  return (
    <>
      <h2 className="page-title">Dashboard</h2>
      <p className="page-desc">Workspaces, projects, batches, and task overview.</p>
      <section className="section">
        <h3>Workspaces</h3>
        {workspaces.length
          ? workspaces.map((w) => (
              <div key={w.id} className="card">
                <h4>{w.name}</h4>
                <p className="meta">{w.description || '—'}</p>
              </div>
            ))
          : <p className="empty">No workspaces.</p>}
      </section>
      <section className="section">
        <h3>Projects</h3>
        {projects.length
          ? projects.map((p) => (
              <div key={p.id} className="card">
                <h4>{p.name}</h4>
                <p className="meta">{p.description || '—'} · Stages: {(p.pipeline_stages || []).join(' → ')}</p>
              </div>
            ))
          : <p className="empty">No projects.</p>}
      </section>
      <section className="section">
        <h3>Batches</h3>
        {batches.length
          ? batches.map((b) => (
              <div key={b.id} className="card">
                <h4>{b.name}</h4>
                <p className="meta">Batch ID: {b.id}</p>
              </div>
            ))
          : <p className="empty">No batches.</p>}
      </section>
      <section className="section">
        <h3>Tasks</h3>
        <div className="card">
          <p><strong>Total:</strong> {tasks.length}</p>
          <p className="meta">
            pending: {byStatus.pending || 0} · claimed: {byStatus.claimed || 0} · in_review: {byStatus.in_review || 0} · done: {byStatus.done || 0}
          </p>
        </div>
      </section>
    </>
  )
}
