import { useState, useEffect } from 'react'
import Tasks from './Tasks'
import './App.css'

const API_URL = 'http://127.0.0.1:8000/api/emails'
const REPLY_API_URL = 'http://127.0.0.1:8000/api/replies/generate'
const SEND_API_URL = 'http://127.0.0.1:8000/api/emails/send'

function extractEmailAddress(value) {
  if (typeof value !== 'string' || !value.trim()) {
    return ''
  }

  const match = value.match(
    /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i
  )

  return match ? match[0] : ''
}


function isNonReplyableEmail(email) {
  if (!email) return false

  const subject = String(email.subject || '')
  const body = String(email.body || '')

  const blockedPhrases = [
    /don['’]t\s+reply\s+to\s+this\s+mail/i,
    /\bno\s+reply\b/i
  ]

  const hasBlockedPhrase = blockedPhrases.some(pattern =>
    pattern.test(subject) || pattern.test(body)
  )

  const senderAddresses = [
    email.sender,
    email.reply_to
  ].flatMap(value =>
    String(value || '').match(
      /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi
    ) || []
  )

  const hasBlockedSender = senderAddresses.some(address => {
    const localPart = address.split('@')[0]

    return /(^|[-_.])no-?reply($|[-_.])/i.test(localPart) ||
           /(^|[-_.])do-?not-?reply($|[-_.])/i.test(localPart)
  })

  return hasBlockedPhrase || hasBlockedSender
}

function App() {
  const [activeTab, setActiveTab] = useState('All Emails')
  const [emails, setEmails] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [selectedEmail, setSelectedEmail] = useState(null)
  // Order of the list an email was opened from, for Previous and Next.
  const [openList, setOpenList] = useState([])

  // AI reply generator state
  const [replyTone, setReplyTone] = useState('Professional')
  const [replyDraft, setReplyDraft] = useState('')
  const [replyDraftEdited, setReplyDraftEdited] = useState(false)
  const [generatingReply, setGeneratingReply] = useState(false)
  const [replyError, setReplyError] = useState('')
  const [copyMessage, setCopyMessage] = useState('')

  const [searchTerm, setSearchTerm] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('All')
  const [showProfile, setShowProfile] = useState(false)
  const [categoryFilter, setCategoryFilter] = useState('All')

  const [actionError, setActionError] = useState('')
  const [updatingEmailId, setUpdatingEmailId] = useState(null)

  // Gmail sending state
  const [recipient, setRecipient] = useState('')
  const [sendSubject, setSendSubject] = useState('')
  const [sendingEmail, setSendingEmail] = useState(false)
  const [sendError, setSendError] = useState('')
  const [sendMessage, setSendMessage] = useState('')
  const [sendRequestId, setSendRequestId] = useState(null)
  const [sendOutcomeUnknown, setSendOutcomeUnknown] = useState(false)
  const [sendCompleted, setSendCompleted] = useState(false)

  const nonReplyableEmail = isNonReplyableEmail(selectedEmail)

  useEffect(() => {
  console.log('sendSubject state:', sendSubject)
}, [sendSubject])

  // Fetch emails initially and refresh automatically every 30 seconds
  useEffect(() => {
    let isMounted = true
    let isInitialLoad = true
    let isFetching = false

    const fetchEmails = async () => {
      // Avoid overlapping requests if a refresh takes longer than 30 seconds
      if (isFetching) return
      isFetching = true

      try {
        if (isInitialLoad && isMounted) {
          setLoading(true)
        }

        const response = await fetch(API_URL)

        if (!response.ok) {
          throw new Error('Failed to fetch emails')
        }

        const data = await response.json()

        if (!Array.isArray(data)) {
          throw new Error('Invalid email data received')
        }

        if (isMounted) {
          setEmails(data)
          setError('')
        }

      } catch (err) {
        console.error('Email fetching error:', err)
        if (isMounted) {
          setError(err.message)
        }
      } finally {
        isFetching = false

        if (isInitialLoad) {
          isInitialLoad = false
          if (isMounted) {
            setLoading(false)
          }
        }
      }
    }

    // Fetch immediately when the dashboard opens
    fetchEmails()

    // Check for newly processed emails every 30 seconds
    const refreshInterval = setInterval(fetchEmails, 30000)

    return () => {
      isMounted = false
      clearInterval(refreshInterval)
    }
  }, [])

  // Use the action flags stored in SQLite and returned by FastAPI.
  const emailData = emails.map(item => ({
    ...item,
    key: String(item.id)
  }))

  // Persist an email action in SQLite through FastAPI.
  const updateEmail = async (email, changes) => {
    if (!email?.id) return

    setActionError('')
    setUpdatingEmailId(String(email.id))

    try {
      const response = await fetch(
        `${API_URL}/${encodeURIComponent(email.id)}/actions`,
        {
          method: 'PATCH',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(changes)
        }
      )

      const data = await response.json()
      if (!response.ok) {
        throw new Error(data.detail || 'Could not update this email')
      }

      setEmails(previous => previous.map(item =>
        String(item.id) === String(email.id) ? data : item
      ))

      setSelectedEmail(previous =>
        previous && String(previous.id) === String(email.id)
          ? { ...data, key: String(data.id) }
          : previous
      )
      return true
    } catch (err) {
      console.error('Email action update error:', err)
      setActionError(err.message || 'Could not save email action')
      return false
    } finally {
      setUpdatingEmailId(null)
    }
  }

  // Toggle star
  const toggleStar = (email) => updateEmail(email, {
    starred: !email.starred
  })

  // Toggle archive
  const toggleArchive = (email) => updateEmail(email, {
    archived: !email.archived
  })

  // Toggle completed
  const toggleCompleted = (email) => updateEmail(email, {
    completed: !email.completed
  })

  // Dashboard statistics
  const activeEmails = emailData.filter(email => !email.archived)
  const unreadCount = activeEmails.filter(
  email => !email.is_read
).length

  const stats = [
    {
      title: 'Total Emails',
      value: activeEmails.length,
      icon: '✉️'
    },
    {
  title: 'Unread',
  value: unreadCount,
  icon: '📩'
},
    {
      title: 'Important',
      value: activeEmails.filter(
        email => email.starred || email.priority === 'High'
      ).length,
      icon: '⭐'
    },
    {
      title: 'Action Required',
      value: activeEmails.filter(
        email => email.action_items?.length > 0 && !email.completed
      ).length,
      icon: '📌'
    },
    {
      title: 'Upcoming Deadlines',
      value: activeEmails.filter(
        email => email.deadlines?.length > 0 && !email.completed
      ).length,
      icon: '⏰'
    }
  ]

  // Sidebar navigation
  const tabs = [
  'All Emails',
  'Unread',
  'Important',
  'Action Items',
  'Deadlines',
  'Scheduled Events',
  'Historical Dates',
  'Completed',
  'Archived',
  'Tasks',
  'Placement',
  'Opportunities',
  'AI & Apps',
  'Work',
  'Personal',
  'Promotion'
]

  // Sidebar filtering
  const sidebarFilteredEmails = emailData.filter(email => {
    switch (activeTab) {
      case 'Unread':
  return !email.archived && !email.is_read
      case 'Important':
        return !email.archived &&
          (email.starred || email.priority === 'High')

      case 'Action Items':
        return !email.archived &&
          email.category !== 'Promotion' &&
          email.action_items?.length > 0 &&
          !email.completed

      case 'Deadlines':
        return !email.archived &&
          email.deadlines?.length > 0 &&
          !email.completed

      case 'Scheduled Events':
        return !email.archived &&
          Array.isArray(email.scheduled_events) &&
          email.scheduled_events.length > 0 &&
          !email.completed

      case 'Historical Dates':
        return !email.archived &&
          Array.isArray(email.historical_dates) &&
          email.historical_dates.length > 0 &&
          !email.completed

      case 'Completed':
        return !email.archived && email.completed

      case 'Placement':
      case 'Opportunities':
      case 'AI & Apps':
      case 'Work':
      case 'Personal':
      case 'Promotion':
        return !email.archived && email.category === activeTab

      case 'Archived':
        return email.archived

      default:
        return !email.archived
    }
  })

  // Search and priority filtering
  // Built from the emails themselves, so new categories appear on their own.
  const categories = [...new Set(emailData.map(e => e.category).filter(Boolean))].sort()

  const filteredEmails = sidebarFilteredEmails
  .filter(email => categoryFilter === 'All' || email.category === categoryFilter)
  .map(email => {
    const term = searchTerm.trim().toLowerCase()

    const senderAddresses = [
      email.sender,
      email.reply_to
    ]
      .flatMap(value => {
        const matches = String(value || '').match(
          /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi
        )
        return matches || []
      })

    const matchedSenderAddress = senderAddresses.find(address =>
      term !== '' && address.toLowerCase().includes(term)
    )

    const searchContent = [
      email.sender,
      email.reply_to,
      email.subject,
      email.body,
      email.snippet,
      email.category,
      email.summary,
      email.priority,
      ...(email.action_items || []),
      ...(email.deadlines || []),
      ...(email.scheduled_events || []),
      ...(email.historical_dates || [])
    ].join(' ').toLowerCase()

    return {
      ...email,
      senderAddressMatched: Boolean(matchedSenderAddress),
      matchedSenderAddress
    }
  })
  .filter(email => {
    const matchesSearch =
      !searchTerm.trim() ||
      [
        email.sender,
        email.reply_to,
        email.subject,
        email.body,
        email.snippet,
        email.category,
        email.summary,
        email.priority,
        ...(email.action_items || []),
        ...(email.deadlines || []),
        ...(email.scheduled_events || []),
        ...(email.historical_dates || [])
      ]
        .join(' ')
        .toLowerCase()
        .includes(searchTerm.trim().toLowerCase())

    const matchesPriority =
      priorityFilter === 'All' ||
      email.priority?.toLowerCase() === priorityFilter.toLowerCase()

    return matchesSearch && matchesPriority
  })

  // Open email details
  
const openEmail = async (email) => {
  // Remember the list now: reading an email can remove it from "Unread".
  if (!selectedEmail) {
    setOpenList(filteredEmails.map(item => item.id))
  }

  setCopyMessage('')
  setSelectedEmail(email)

  console.log('Selected email:', email)
  console.log('Original subject:', email.subject)

  // Mark as read in Gmail and MailPilot.
  if (!email.is_read) {
  await updateEmail(email, {
    is_read: true
  })
}

  const replyAddress = extractEmailAddress(email.reply_to)
  const senderAddress = extractEmailAddress(email.sender)

  const isNoReply = /^(no[-_.]?reply|do[-_.]?not[-_.]?reply)@/i
    .test(senderAddress)

  setRecipient(
    replyAddress || (isNoReply ? '' : senderAddress)
  )

  const originalSubject = (email.subject || '').trim()

  setSendSubject(
    originalSubject
      ? (/^re:/i.test(originalSubject)
          ? originalSubject
          : `Re: ${originalSubject}`)
      : ''
  )

  setReplyDraft('')
  setReplyDraftEdited(false)
  setReplyError('')
  setSendError('')
  setSendMessage('')
  setSendRequestId(null)
  setSendOutcomeUnknown(false)
  setSendCompleted(false)
}

  const position = selectedEmail ? openList.indexOf(selectedEmail.id) : -1

  const showNeighbour = (step) => {
    const next = emails.find(item => item.id === openList[position + step])
    if (!next) return
    if (replyDraftEdited && !window.confirm('Discard your edited reply?')) return
    openEmail(next)
    window.scrollTo(0, 0)
  }

  const navBusy = sendingEmail || generatingReply || updatingEmailId !== null

  // Return to dashboard
  const closeEmail = () => {
    setSelectedEmail(null)
    setReplyDraft('')
    setReplyDraftEdited(false)
    setReplyError('')
    setCopyMessage('')
  }

  // Generate an AI reply using the email stored in SQLite
  
const generateReply = async () => {
  if (!selectedEmail || generatingReply) return

  if (replyDraftEdited) {
    const confirmed = window.confirm(
      'You have edited this reply. Regenerating will replace your changes. Continue?'
    )

    if (!confirmed) return
  }

  try {
    setGeneratingReply(true)
    setReplyError('')
    setCopyMessage('')

    const response = await fetch(REPLY_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        email_id: selectedEmail.id,
        tone: replyTone
      })
    })

    const data = await response.json()

    if (!response.ok) {
      const detail = typeof data.detail === 'string'
        ? data.detail
        : data.detail?.message || 'Could not generate a reply'

      throw new Error(detail)
    }

    if (!data.reply) {
      throw new Error('The AI returned an empty reply')
    }

    const cleanedReply = data.reply.replace(
      /^\s*Subject\s*:\s*[^\r\n]*(?:\r?\n)+/i,
      ''
    )

    // Replace the old draft only after successful generation.
    console.log('NEW AI REPLY:', cleanedReply.trim())
    console.log('SELECTED TONE:', replyTone)

    setReplyDraft(cleanedReply.trim())
    setReplyDraftEdited(false)
    console.log('Draft replacement triggered')

  } catch (err) {
    console.error('Reply generation error:', err)
    setReplyError(
      err.message || 'Something went wrong while generating the reply'
    )
  } finally {
    setGeneratingReply(false)
  }
}
  // Copy the editable reply draft
  const copyReply = async () => {
    if (!replyDraft) return

    try {
      await navigator.clipboard.writeText(replyDraft)
      setCopyMessage('Reply copied to clipboard')
    } catch (err) {
      console.error('Clipboard error:', err)
      setCopyMessage('Copy failed. Please select and copy the text manually.')
    }
  }
  // Send the reviewed reply through Gmail
const handleSendEmail = async () => {
  if (!selectedEmail || !recipient.trim() ||
      !sendSubject.trim() || !replyDraft.trim()) {
    setSendError('Please complete all email fields before sending.')
    return
  }

  if (sendOutcomeUnknown || sendCompleted) {
    setSendError(
      'This send attempt cannot be repeated. Check your Gmail Sent folder first.'
    )
    return
  }

  // Additional safeguard for optional replies
if (!selectedEmail.reply_required) {
  const optionalConfirmed = window.confirm(
    'This email is marked "No Reply Required". ' +
    'Sending an acknowledgement may be unnecessary. ' +
    'Do you still want to continue?'
  )

  if (!optionalConfirmed) return
}

if (nonReplyableEmail) {
  setSendError(
    'This email does not accept replies. Sending is disabled.'
  )
  return
}
// Final sending confirmation
const confirmed = window.confirm(
  `Are you sure you want to send this email to ${recipient}?`
)

if (!confirmed) return

  // Keep the same ID for this particular attempt.
  const requestId = sendRequestId || crypto.randomUUID()
  setSendRequestId(requestId)

  setSendingEmail(true)
  setSendError('')
  setSendMessage('')

  try {
    const response = await fetch(SEND_API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        request_id: requestId,
        email_id: selectedEmail.id,
        recipient: recipient.trim(),
        subject: sendSubject.trim(),
        body: replyDraft.trim(),
        approved: true
      })
    })

    const data = await response.json()

    if (!response.ok) {
      const detail = data.detail
      if (response.status === 403) {
        setSendError(
          typeof detail === 'string'
            ? detail
            : detail?.message || 'Sending is blocked for this email.'
        )
        return
      }
      if (response.status === 409 || response.status === 502) {
        setSendOutcomeUnknown(true)
        setSendError(
          typeof detail === 'string'
            ? detail
            : detail?.message ||
              'The sending outcome is uncertain. Check Gmail Sent before taking further action.'
        )
        return
      }

      throw new Error(
        typeof detail === 'string'
          ? detail
          : 'Email could not be sent. Please review the fields.'
      )
    }

    setSendCompleted(true)
    setSendMessage(
      `Email sent successfully to ${data.recipient}.`
    )

  } catch (error) {
    console.error('Email sending error:', error)

    // A network failure may happen after Gmail has accepted the email.
    setSendOutcomeUnknown(true)
    setSendError(
      'The connection failed and the sending outcome is uncertain. Check Gmail Sent before taking further action.'
    )

  } finally {
    setSendingEmail(false)
  }
}

  // Reset filters
  const resetFilters = () => {
    setSearchTerm('')
    setPriorityFilter('All')
    setCategoryFilter('All')
  }

  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">

        <h2>MailPilot<span>.</span></h2>

        <nav>
          {tabs.map(tab => (
  <button
    key={tab}
    className={activeTab === tab ? 'active' : ''}
    onClick={() => {
      setActiveTab(tab)
      setSelectedEmail(null)
      resetFilters()
    }}
  >
    <span>{tab}</span>

    {tab === 'Unread' && unreadCount > 0 && (
      <span className="nav-count">
        {unreadCount}
      </span>
    )}
  </button>
))}
        </nav>

        <div className="sidebar-bottom">
          AI Powered Email Assistant
        </div>

      </aside>

      {/* Main Content */}
      <main className="main">

        {activeTab === 'Tasks' ? <Tasks /> : !selectedEmail ? (

          <>

            {/* Dashboard Header */}
            <header>

              <div>
                <h1>Dashboard</h1>
                <p>
                  Welcome back! Here's your email overview.
                </p>
              </div>

              <div className="profile-menu">
                <button
                  className="profile"
                  aria-label="Your profile"
                  aria-expanded={showProfile}
                  onClick={() => setShowProfile(open => !open)}
                >
                  MC
                </button>
                {showProfile && (
                  <div className="profile-card">
                    <strong>{import.meta.env.VITE_USER_NAME || 'Name not set'}</strong>
                    <span>{import.meta.env.VITE_USER_EMAIL || 'Email not set'}</span>
                  </div>
                )}
              </div>

            </header>

            {/* Statistics */}
            <section className="stats">

              {stats.map(stat => (
                <div className="stat-card" key={stat.title}>

                  <span>{stat.icon}</span>
                  <p>{stat.title}</p>

                  <h2>
                    {stat.value.toString().padStart(2, '0')}
                  </h2>

                </div>
              ))}

            </section>

            {/* Email Section */}
            <section className="email-section">

              <div className="section-heading">

                <div>
                  <h2>{activeTab}</h2>
                  <p>Your latest email insights</p>
                </div>

              </div>

              {actionError && (
                <p className="error-message" role="alert">{actionError}</p>
              )}

              {/* Search and Filters */}
              <div className="email-controls">

                <div className="search-box">
                  <span>🔍</span>

                  <input
                    type="text"
                    placeholder="Search emails..."
                    value={searchTerm}
                    onChange={e => setSearchTerm(e.target.value)}
                  />

                  {searchTerm && (
                    <button
                      className="clear-search"
                      onClick={() => setSearchTerm('')}
                    >
                      ×
                    </button>
                  )}
                </div>

                <select
                  className="priority-filter"
                  value={priorityFilter}
                  onChange={e => setPriorityFilter(e.target.value)}
                >
                  <option value="All">All Priorities</option>
                  <option value="High">High Priority</option>
                  <option value="Medium">Medium Priority</option>
                  <option value="Low">Low Priority</option>
                </select>

                <select
                  className="priority-filter"
                  aria-label="Category"
                  value={categoryFilter}
                  onChange={e => setCategoryFilter(e.target.value)}
                >
                  <option value="All">All Categories</option>
                  {categories.map(name => (
                    <option key={name} value={name}>{name}</option>
                  ))}
                </select>

                <button
                  className="reset-filter"
                  onClick={resetFilters}
                >
                  Reset
                </button>

              </div>

              {!loading && !error && (
                <p className="results-count">
                  Showing {filteredEmails.length} emails
                </p>
              )}

              {loading && (
                <p className="status-message">
                  Loading your emails...
                </p>
              )}

              {error && (
                <p className="error-message">
                  {error}. Please check your backend.
                </p>
              )}

              {/* Email List */}
              {!loading && !error && (

                <div className="email-list">

                  {filteredEmails.length > 0 ? (

                    filteredEmails.map(email => (

                      <div
                        className={`email-card ${
  email.completed ? 'completed-card' : ''
} ${
  !email.is_read ? 'unread-card' : ''
}`}
                        key={email.key}
                        onClick={() => openEmail(email)}
                        role="button"
                        tabIndex={0}
                        onKeyDown={e => {
                          if (e.key === 'Enter') openEmail(email)
                        }}
                      >

                        

                      <div className="email-info">

                            <h3>
                              {email.category || 'General'}

                              {!email.is_read && (
                                <span className="unread-label">
                                  ● Unread
                                </span>
                              )}

                              {email.completed && (
                                <span className="completed-label">
                                  Completed
                                </span>
                              )}
                            </h3>

                          <p>
                            {email.summary || 'No summary available'}
                          </p>
                          {email.senderAddressMatched && (
                            <span className="sender-match-label">
                              ✓ Matched sender address: {email.matchedSenderAddress}
                            </span>
                          )}

                      </div>

                        <span className="category">
                          {email.category || 'General'}
                        </span>

                        <span className={`priority ${(email.priority || 'Low').toLowerCase()}`}>
                          {email.priority || 'Low'}
                        </span>

                        {/* Email Actions */}
                        <div
                          className="email-actions"
                          onClick={e => e.stopPropagation()}
                        >

                          <button
                            className={`action-btn ${email.starred ? 'starred' : ''}`}
                            title="Star email"
                            aria-label="Star email"
                            disabled={updatingEmailId === String(email.id)}
                            onClick={() => toggleStar(email)}
                          >
                            {email.starred ? '★' : '☆'}
                          </button>

                          <button
                            className="action-btn"
                            title={email.completed ? 'Mark incomplete' : 'Mark completed'}
                            disabled={updatingEmailId === String(email.id)}
                            onClick={() => toggleCompleted(email)}
                          >
                            {email.completed ? '↩' : '✓'}
                          </button>

                          <button
                            className="action-btn"
                            title={email.archived ? 'Unarchive email' : 'Archive email'}
                            disabled={updatingEmailId === String(email.id)}
                            onClick={() => toggleArchive(email)}
                          >
                            {email.archived ? '↩' : '▣'}
                          </button>

                        </div>

                      </div>

                    ))

                  ) : (

                    <div className="empty-state">
                      <span>📭</span>
                      <h3>No emails found</h3>
                      <p>Try changing your search or filters.</p>

                      <button
                        className="reset-filter"
                        onClick={resetFilters}
                      >
                        Clear Filters
                      </button>
                    </div>

                  )}

                </div>

              )}

            </section>

          </>

        ) : (

          /* Email Details */
          <section className="email-detail">

            <button className="back-button" onClick={closeEmail}>
              ← Back to Emails
            </button>

            <div className="email-nav">
              <button
                onClick={() => showNeighbour(-1)}
                disabled={navBusy || position <= 0}
              >
                Previous
              </button>
              <span>{position + 1} of {openList.length}</span>
              <button
                onClick={() => showNeighbour(1)}
                disabled={navBusy || position < 0 || position >= openList.length - 1}
              >
                Next
              </button>
            </div>

            <div className="detail-header">
              <h1>Email Details</h1>

              <span className={`priority ${(selectedEmail.priority || 'Low').toLowerCase()}`}>
                {selectedEmail.priority || 'Low'} Priority
              </span>
            </div>

            <div className="detail-card">

              <h2>{selectedEmail.category || 'General'}</h2>

              <div className="detail-meta">
                <span>Category: {selectedEmail.category || 'General'}</span>
                <span>Priority: {selectedEmail.priority || 'Low'}</span>
              </div>

              <hr />

              <div className="detail-section">
                <h3>From</h3>
                <p>{selectedEmail.sender || 'Sender information unavailable.'}</p>
              </div>

              <div className="detail-section">
                <h3>AI Email Summary</h3>
                <p>{selectedEmail.summary || 'No summary available.'}</p>
              </div>

              <div className="detail-section">
                <h3>⏰ Action Deadlines</h3>
                <p className="temporal-help">
                  Dates by which you need to complete or submit something.
                </p>

                {selectedEmail.deadlines?.length > 0 ? (
                  <ul>
                    {selectedEmail.deadlines.map((deadline, index) => (
                      <li key={index}>{deadline}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No action deadlines identified.</p>
                )}
              </div>

              <div className="detail-section">
                <h3>📦 Scheduled Events</h3>
                <p className="temporal-help">
                  Future events such as deliveries, meetings or appointments.
                </p>

                {selectedEmail.scheduled_events?.length > 0 ? (
                  <ul>
                    {selectedEmail.scheduled_events.map((event, index) => (
                      <li key={index}>{event}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No scheduled events identified.</p>
                )}
              </div>

              <div className="detail-section">
                <h3>🗓️ Historical Dates</h3>
                <p className="temporal-help">
                  Dates or events that have already happened.
                </p>

                {selectedEmail.historical_dates?.length > 0 ? (
                  <ul>
                    {selectedEmail.historical_dates.map((date, index) => (
                      <li key={index}>{date}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No historical dates identified.</p>
                )}
              </div>

              <div className="detail-section">
                <h3>📌 Action Items</h3>

                {selectedEmail.action_items?.length > 0 ? (
                  <ul>
                    {selectedEmail.action_items.map((action, index) => (
                      <li key={index}>{action}</li>
                    ))}
                  </ul>
                ) : (
                  <p>No action items identified.</p>
                )}
              </div>

              <div className="detail-section">
                <h3>Reply Status</h3>

                <span className={`reply-status ${
                  selectedEmail.reply_required ? 'required' : 'not-required'
                }`}>
                  {selectedEmail.reply_required
                    ? 'Reply Required'
                    : 'No Reply Required'}
                </span>
              </div>

              {/* AI Reply Generator */}
              <div className="reply-generator">
                <div className="reply-generator-heading">
                  <div>
                    <h3>AI Reply Assistant</h3>
                    <p>Generate a draft based on this email's context.</p>
                  </div>
                  <span className="ai-label">AI POWERED</span>
                </div>

                <label htmlFor="reply-tone">Reply tone</label>
                {selectedEmail.reply_required ? (
                  <div className="reply-guidance reply-needed">
                    <strong>Response recommended</strong>
                    <p>This email requires a response. Generate a contextual reply.</p>
                  </div>
                ) : (
                  <div className="reply-guidance reply-optional">
                    <strong>No response required</strong>
                    <p>
                      You probably don't need to reply to this email.
                      You can still generate an optional acknowledgement if you wish.
                    </p>
                  </div>
                )}
                <select
                  id="reply-tone"
                  className="reply-tone-select"
                  value={replyTone}
                  onChange={e => setReplyTone(e.target.value)}
                  disabled={generatingReply}
                >
                  <option value="Professional">Professional</option>
                  <option value="Friendly">Friendly</option>
                  <option value="Concise">Concise</option>
                </select>

                <button
                  type="button"
                  className="generate-reply-btn"
                  onClick={generateReply}
                  disabled={generatingReply || !selectedEmail.summary}
                >
                  {generatingReply
                    ? 'Generating reply...'
                    : selectedEmail.reply_required
                      ? '✦ Generate Reply'
                      : '✦ Generate Optional Reply'}
                </button>

                {replyError && (
                  <p className="reply-error">{replyError}</p>
                )}

                {replyDraft && (
                  <div className="reply-draft-container">
                    <label htmlFor="reply-draft">Generated reply (you can edit this)</label>
                    <label htmlFor="send-recipient">To</label>
                    <input
                      id="send-recipient"
                      type="email"
                      className="send-email-input"
                      value={recipient}
                      onChange={e => setRecipient(e.target.value)}
                      disabled={sendingEmail || sendCompleted || sendOutcomeUnknown}
                      required
                    />

                    <label htmlFor="send-subject">Subject</label>
                    <input
                      id="send-subject"
                      type="text"
                      className="send-email-input"
                      value={sendSubject}
                      onChange={e => setSendSubject(e.target.value)}
                      disabled={sendingEmail || sendCompleted || sendOutcomeUnknown}
                      required
                    />
                    <textarea
                      id="reply-draft"
                      className="reply-draft"
                      value={replyDraft}
                      onChange={e => {
                        setReplyDraft(e.target.value)
                        setReplyDraftEdited(true)
                        setCopyMessage('')
                      }}
                      rows={9}
                    />

                    <div className="reply-draft-actions">
                      <button
                        type="button"
                        className="copy-reply-btn"
                        onClick={copyReply}
                      >
                        Copy Reply
                      </button>
                      <button
                        type="button"
                        className="regenerate-reply-btn"
                        onClick={generateReply}
                        disabled={generatingReply}
                      >
                        Regenerate
                      </button>
                      <button
                        type="button"
                        className="send-email-btn"
                        onClick={handleSendEmail}
                        disabled={
                          nonReplyableEmail ||
                          sendingEmail ||
                          sendCompleted ||
                          sendOutcomeUnknown ||
                          !recipient.trim() ||
                          !sendSubject.trim() ||
                          !replyDraft.trim()
                        }
                        title={
                          nonReplyableEmail
                            ? 'Replies are disabled for this email'
                            : 'Send email'
                        }
                      >
                        {sendingEmail
                          ? 'Sending...'
                          : sendCompleted
                            ? '✓ Sent'
                            : sendOutcomeUnknown
                              ? 'Sending Status Unknown'
                              : '✉ Send Email'}
                      </button>
                      {nonReplyableEmail && (
                        <p className="send-error">
                          This email does not accept replies. Sending is disabled.
                        </p>
                      )}
                    </div>
                    {sendError && (
                      <p className="reply-error" role="alert">
                        {sendError}
                      </p>
                    )}

                    {sendMessage && (
                      <p className="send-success" role="status">
                        {sendMessage}
                      </p>
                    )}
                    {copyMessage && (
                      <p className="copy-message">{copyMessage}</p>
                    )}
                    <p className="reply-disclaimer">
                      Review and edit this draft before sending it. MailPilot does not send it automatically.
                    </p>
                  </div>
                )}
              </div>

              {actionError && (
                <p className="error-message" role="alert">{actionError}</p>
              )}

              {/* Management Actions */}
              <div className="detail-actions">

                <button
                  className={`management-btn ${selectedEmail.starred ? 'starred' : ''}`}
                  disabled={updatingEmailId === String(selectedEmail.id)}
                  onClick={() => toggleStar(selectedEmail)}
                >
                  {selectedEmail.starred ? '★ Starred' : '☆ Star Important'}
                </button>

                <button
                  className="management-btn complete-btn"
                  disabled={updatingEmailId === String(selectedEmail.id)}
                  onClick={() => toggleCompleted(selectedEmail)}
                >
                  {selectedEmail.completed
                    ? '↩ Mark Incomplete'
                    : '✓ Mark Completed'}
                </button>

                <button
                  className="management-btn archive-btn"
                  disabled={updatingEmailId === String(selectedEmail.id)}
                  onClick={async () => {
                    const saved = await toggleArchive(selectedEmail)
                    if (saved) closeEmail()
                  }}
                >
                  {selectedEmail.archived
                    ? '↩ Unarchive Email'
                    : '▣ Archive Email'}
                </button>

              </div>

            </div>

          </section>

        )}

      </main>

    </div>
  )
}

export default App
