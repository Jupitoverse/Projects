import { useState, useEffect } from 'react'
import { api } from '../api'

export function ReviewerQueue() {
  const [tasks, setTasks] = useState([])
  const [current, setCurrent] = useState(null)
  const [annotations, setAnnotations] = useState([])
  const [loading, setLoading] = useState(true)

  const load = () => {
    api('/queue/review')
      .then(setTasks)
      .catch(console.error)
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [])

  const openTask = (task) => {
    setCurrent(task)
    api(`/tasks/${task.id}/annotations`)
      .then(setAnnotations)
      .catch(console.error)
  }

  const approve = (taskId) => {
    api(`/queue/review/${taskId}/approve`, { method: 'POST' })
      .then(() => { setCurrent(null); load() })
      .catch((e) => alert(e.message))
  }

  const submitReview = (taskId, response) => {
    api(`/queue/review/${taskId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ response }),
    })
      .then(() => { setCurrent(null); load() })
      .catch((e) => alert(e.message))
  }

  if (loading) return <p className="page-desc">Loading…</p>

  return (
    <>
      <h2 className="page-title">Review Queue</h2>
      <p className="page-desc">Tasks waiting for your review.</p>
      <section className="section">
        {tasks.length
          ? tasks.map((t) => (
              <div key={t.id} className="card">
                <span className="badge in_review">in review</span>
                <span> Task #{t.id} · {(t.content?.text || '').slice(0, 50)}…</span>
                <button type="button" className="btn btn-primary" style={{ marginTop: 8 }} onClick={() => openTask(t)}>
                  Review
                </button>
              </div>
            ))
          : <p className="empty">No tasks in review.</p>}
      </section>
      {current && (
        <ReviewPanel
          task={current}
          annotations={annotations}
          onClose={() => setCurrent(null)}
          onApprove={() => approve(current.id)}
          onSubmit={(response) => submitReview(current.id, response)}
        />
      )}
    </>
  )
}

function ReviewPanel({ task, annotations, onClose, onApprove, onSubmit }) {
  const [notes, setNotes] = useState('')
  const raterAnn = annotations.find((a) => a.pipeline_stage === 'L1')

  return (
    <section className="section card task-panel">
      <h4>Task #{task.id}</h4>
      <div className="task-content">
        {(task.content?.text || JSON.stringify(task.content))}
      </div>
      {raterAnn && (
        <div className="annotation-preview">
          <strong>Rater (L1):</strong> Sentiment: {raterAnn.response?.sentiment || '—'} · Notes: {raterAnn.response?.notes || '—'}
        </div>
      }
      <label>Your notes</label>
      <textarea value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Optional" rows={3} />
      <div style={{ marginTop: 16, display: 'flex', gap: 8 }}>
        <button type="button" className="btn btn-primary" onClick={onApprove}>
          Approve
        </button>
        <button type="button" className="btn btn-secondary" onClick={() => onSubmit({ notes })}>
          Submit with edits
        </button>
        <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
      </div>
    </section>
  )
}
