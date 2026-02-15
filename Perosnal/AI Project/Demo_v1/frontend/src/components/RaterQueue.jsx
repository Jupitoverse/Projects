import { useState, useEffect } from 'react'
import { api } from '../api'

export function RaterQueue() {
  const [myTasks, setMyTasks] = useState([])
  const [currentTask, setCurrentTask] = useState(null)
  const [loading, setLoading] = useState(true)

  const load = () => {
    api('/queue/my-tasks')
      .then(setMyTasks)
      .catch(console.error)
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [])

  const claimNext = () => {
    api('/queue/next')
      .then((task) => task ? setCurrentTask(task) : alert('No pending tasks.'))
      .catch((e) => alert(e.message))
  }

  const openTask = (task) => setCurrentTask(task)
  const closeTask = () => {
    setCurrentTask(null)
    load()
  }

  const submitAnnotation = (taskId, response) => {
    api(`/queue/tasks/${taskId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ response }),
    })
      .then(closeTask)
      .catch((e) => alert(e.message))
  }

  if (loading) return <p className="page-desc">Loading…</p>

  return (
    <>
      <h2 className="page-title">My Queue</h2>
      <p className="page-desc">Claim a task, annotate, and submit for review.</p>
      <button type="button" className="btn btn-primary" onClick={claimNext}>
        Get next task
      </button>
      <section className="section">
        <h3>Your claimed tasks</h3>
        {myTasks.length
          ? myTasks.map((t) => (
              <div key={t.id} className="card">
                <span className="badge claimed">claimed</span>
                <span> Task #{t.id} · {(t.content?.text || '').slice(0, 50)}…</span>
                <button type="button" className="btn btn-primary" style={{ marginTop: 8 }} onClick={() => openTask(t)}>
                  Annotate
                </button>
              </div>
            ))
          : <p className="empty">No claimed tasks. Click « Get next task » to claim one.</p>}
      </section>
      {currentTask && (
        <TaskAnnotate
          task={currentTask}
          onClose={closeTask}
          onSubmit={(response) => submitAnnotation(currentTask.id, response)}
        />
      )}
    </>
  )
}

function TaskAnnotate({ task, onClose, onSubmit }) {
  const [sentiment, setSentiment] = useState('')
  const [notes, setNotes] = useState('')

  return (
    <section className="section card task-panel">
      <h4>Task #{task.id}</h4>
      <div className="task-content">
        {(task.content?.text || JSON.stringify(task.content))}
      </div>
      <label>Sentiment</label>
      <select value={sentiment} onChange={(e) => setSentiment(e.target.value)}>
        <option value="">—</option>
        <option value="positive">Positive</option>
        <option value="neutral">Neutral</option>
        <option value="negative">Negative</option>
      </select>
      <label>Notes (optional)</label>
      <textarea value={notes} onChange={(e) => setNotes(e.target.value)} placeholder="Optional notes" rows={3} />
      <div style={{ marginTop: 16, display: 'flex', gap: 8 }}>
        <button type="button" className="btn btn-primary" onClick={() => onSubmit({ sentiment, notes })}>
          Submit for review
        </button>
        <button type="button" className="btn btn-secondary" onClick={onClose}>Cancel</button>
      </div>
    </section>
  )
}
