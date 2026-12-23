import { useEffect, useState } from 'react'
import './Tasks.css'

const URL = 'http://127.0.0.1:8000/api/tasks'
const TABS = ['pending', 'completed', 'historical', 'archived']

export default function Tasks() {
  const [tasks, setTasks] = useState([])
  const [tab, setTab] = useState('pending')
  const [message, setMessage] = useState('Loading tasks...')
  const [version, setVersion] = useState(0)

  useEffect(() => {
    fetch(`${URL}/board`)
      .then(res => res.ok ? res.json() : Promise.reject())
      .then(data => { setTasks(data); setMessage('') })
      .catch(() => setMessage('Could not load tasks. Is the backend running?'))
  }, [version])

  const setStatus = async (id, status) => {
    try {
      const res = await fetch(`${URL}/${id}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status })
      })
      if (!res.ok) throw new Error()
      setMessage('')
      setVersion(v => v + 1)
    } catch {
      setMessage('Could not update the task.')
    }
  }

  const groups = {}
  tasks.filter(t => t.tab === tab).forEach(t => {
    const name = t.organization || 'Other'
    groups[name] = [...(groups[name] || []), t]
  })

  return (
    <section className="task-board">
      <header className="task-header">
        <h2>Tasks</h2>
        <nav className="task-tabs">
          {TABS.map(name => (
            <button key={name} className={tab === name ? 'active' : ''} onClick={() => setTab(name)}>
              {name}<span>{tasks.filter(t => t.tab === name).length}</span>
            </button>
          ))}
        </nav>
      </header>

      {message && <p role="status">{message}</p>}
      {!message && Object.keys(groups).length === 0 && (
        <p className="task-empty">No {tab} tasks.</p>
      )}

      {Object.keys(groups).sort().map(name => (
        <details key={name} className="task-group">
          <summary>
            <i style={{ '--hue': [...name].reduce((h, c) => h + c.charCodeAt(0) * 7, 0) % 360 }}>
              {name[0].toUpperCase()}
            </i>
            <b>{name}</b>
            <span>{groups[name].length} {groups[name].length === 1 ? 'task' : 'tasks'}</span>
          </summary>
          <ul>
            {groups[name].map(task => (
              <li key={task.id} className={task.tab}>
                <button
                  className="task-check"
                  disabled={task.locked || task.status !== 'pending'}
                  aria-label={`Complete: ${task.title}`}
                  onClick={() => setStatus(task.id, 'completed')}
                >
                  {task.tab === 'completed' ? '✓' : ''}
                </button>
                <div>
                  <strong>{task.title}</strong>
                  <small>{task.subject}</small>
                  {task.dates.map(date => <time key={date}>{date}</time>)}
                </div>
                {!task.locked && (
                  <button
                    className="task-action"
                    onClick={() => setStatus(task.id, task.status === 'pending' ? 'archived' : 'pending')}
                  >
                    {task.status === 'pending' ? 'Archive' : 'Restore'}
                  </button>
                )}
              </li>
            ))}
          </ul>
        </details>
      ))}
    </section>
  )
}
