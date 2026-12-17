import { useCallback, useEffect, useRef, useState } from 'react'
import axios from 'axios'
import {
  LayoutDashboard, Ticket, PlusCircle, LogOut,
  Search, Bell, User, Clock, CheckCircle, AlertCircle,
  Headset, ShieldCheck, RefreshCw, Eye, EyeOff,
  ArrowRight, Sparkles, LifeBuoy, Zap, FileText, Upload, Activity
} from 'lucide-react'
import './App.css'

const API_BASE = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
const API = `${API_BASE}/api/v1`

type TicketType = {
  id: number
  title: string
  description: string
  category: string
  priority: string
  status: string
  created_by: number
  created_at: string
}

type AISource = {
  document: string
  section: string
  page: number | null
  source: string
}

type AIMessage = {
  role: 'user' | 'assistant'
  content: string
  sources: AISource[]
  supported: boolean
}

type DocumentType = {
  id: number
  title: string
  filename: string
  file_size: number
  processing_status: 'pending' | 'processed' | 'failed'
  created_at: string
}

type AIRequestEvent = {
  id: number
  model_name: string
  request_type: string
  latency_ms: number
  retrieval_duration_ms: number | null
  prompt_tokens: number | null
  completion_tokens: number | null
  estimated_cost: number | null
  success: boolean
  created_at: string
}

type AIMonitoringData = {
  total_requests: number
  successful_requests: number
  failed_requests: number
  average_latency_ms: number | null
  average_retrieval_duration_ms: number | null
  input_tokens: number | null
  output_tokens: number | null
  token_usage_requests: number
  estimated_cost: number | null
  cost_requests: number
  recent_requests: AIRequestEvent[]
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || '')
  const [role, setRole] = useState('employee')
  const [userName, setUserName] = useState('')
  const [page, setPage] = useState('dashboard')
  const [tickets, setTickets] = useState<TicketType[]>([])
  const [selectedTicket, setSelectedTicket] = useState<TicketType | null>(null)
  const [loading, setLoading] = useState(false)
  const [isRegister, setIsRegister] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('Technical Support')
  const [priority, setPriority] = useState('medium')

  // Document management state
  const [documents, setDocuments] = useState<DocumentType[]>([])
  const [documentTitle, setDocumentTitle] = useState('')
  const [documentFile, setDocumentFile] = useState<File | null>(null)
  const [documentsLoading, setDocumentsLoading] = useState(false)
  const [documentUploading, setDocumentUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [monitoring, setMonitoring] = useState<AIMonitoringData | null>(null)
  const [monitoringLoading, setMonitoringLoading] = useState(false)

  // AI Policy Assistant state
  const [aiQuestion, setAiQuestion] = useState('')
  const [aiMessages, setAiMessages] = useState<AIMessage[]>([])
  const [aiLoading, setAiLoading] = useState(false)
  const [aiError, setAiError] = useState('')
  const aiRequestController = useRef<AbortController | null>(null)

  const headers = { Authorization: `Bearer ${token}` }

  async function loadTickets(ticketRole: string = role) {
    if (!token) return
    setLoading(true)
    try {
      const endpoint = ticketRole === 'admin' ? '/tickets' : '/tickets/my-tickets'
      const response = await axios.get(`${API}${endpoint}`, { headers })
      setTickets(response.data)
      setError('')
    } catch {
      setTickets([])
      setError('Unable to load tickets. Please try logging in again.')
    } finally {
      setLoading(false)
    }
  }

  async function loadDocuments() {
    if (!token || role !== 'admin') return

    setDocumentsLoading(true)
    try {
      const response = await axios.get(`${API}/documents/`, { headers })
      setDocuments(response.data)
      setError('')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Unable to load documents.')
    } finally {
      setDocumentsLoading(false)
    }
  }

  async function loadMonitoring() {
    if (!token || role !== 'admin') return

    setMonitoringLoading(true)
    try {
      const response = await axios.get(`${API}/monitoring/ai`, { headers })
      setMonitoring(response.data)
      setError('')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Unable to load AI monitoring data.')
    } finally {
      setMonitoringLoading(false)
    }
  }

  const logout = useCallback(() => {
    aiRequestController.current?.abort()
    aiRequestController.current = null
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    setToken('')
    setRole('employee')
    setTickets([])
    setLoading(false)
    setUserName('')
    setEmail('')
    setPassword('')
    setFullName('')
    setTitle('')
    setDescription('')
    setCategory('Technical Support')
    setPriority('medium')
    setDocuments([])
    setDocumentTitle('')
    setDocumentFile(null)
    setDocumentsLoading(false)
    setDocumentUploading(false)
    setUploadProgress(0)
    setMonitoring(null)
    setMonitoringLoading(false)
    setAiQuestion('')
    setAiMessages([])
    setAiLoading(false)
    setAiError('')
    setError('')
    setSuccess('')
    setIsRegister(false)
    setShowPassword(false)
    setPage('dashboard')
  }, [])

  async function uploadDocument(e: React.FormEvent) {
      e.preventDefault()
      setError('')
      setSuccess('')

      if (role !== 'admin') {
        setError('Administrator access is required.')
        return
      }

      if (!documentFile) {
        setError('Select a PDF file to upload.')
        return
      }

      if (documentFile.size > 10 * 1024 * 1024) {
        setError('The PDF must be 10 MB or smaller.')
        return
      }

      if (!documentFile.name.toLowerCase().endsWith('.pdf')) {
        setError('Only PDF files are supported.')
        return
      }

      const formData = new FormData()
      formData.append('title', documentTitle)
      formData.append('file', documentFile)

      setDocumentUploading(true)
      setUploadProgress(0)

      try {
        const response = await axios.post(`${API}/documents/upload`, formData, {
          headers: {
            ...headers,
          },
          onUploadProgress: event => {
            if (event.total) {
              setUploadProgress(Math.round((event.loaded * 100) / event.total))
            }
          },
        })

        setDocumentTitle('')
        setDocumentFile(null)
        const fileInput = document.getElementById('document-file') as HTMLInputElement | null
        if (fileInput) fileInput.value = ''
        await loadDocuments()

        const processingStatus = response.data?.document?.processing_status
        if (processingStatus === 'processed') {
          setSuccess('Document uploaded and processed successfully.')
        } else if (processingStatus === 'failed') {
          setError('Document was uploaded, but processing failed. Check the document status and try again.')
        } else if (processingStatus === 'pending') {
          setSuccess('Document uploaded. Processing is pending.')
        } else {
          setError('Upload completed, but the response did not confirm document processing status.')
        }
      } catch (err: any) {
        setError(err.response?.data?.detail || 'Unable to upload the document.')
      } finally {
        setDocumentUploading(false)
        setUploadProgress(0)
      }
  }

  useEffect(() => {
    if (!token) return

    let active = true
    const authHeaders = { Authorization: `Bearer ${token}` }

    async function loadAuthenticatedUserAndTickets() {
      try {
        const profile = await axios.get(`${API}/auth/me`, { headers: authHeaders })
        if (!active) return

        const authenticatedRole = profile.data.role
        setUserName(profile.data.full_name)
        setRole(authenticatedRole)
        localStorage.setItem('role', authenticatedRole)

        const endpoint = authenticatedRole === 'admin' ? '/tickets' : '/tickets/my-tickets'
        setLoading(true)
        try {
          const response = await axios.get(`${API}${endpoint}`, { headers: authHeaders })
          if (!active) return
          setTickets(response.data)
          setError('')
        } catch {
          if (active) {
            setTickets([])
            setError('Unable to load tickets. Please try logging in again.')
          }
        } finally {
          if (active) setLoading(false)
        }
      } catch {
        if (active) logout()
      }
    }

    void loadAuthenticatedUserAndTickets()

    return () => {
      active = false
    }
  }, [token, logout])

  useEffect(() => {
    if (token && role === 'admin' && page === 'documents') {
      loadDocuments()
    }
  }, [token, role, page])

  useEffect(() => {
    if (token && role === 'admin' && page === 'monitoring') {
      loadMonitoring()
    }
  }, [token, role, page])

  async function handleAuth(e: React.FormEvent) {
    e.preventDefault()
    setError('')
    setSuccess('')
    try {
      if (isRegister) {
        await axios.post(`${API}/auth/register`, {
          full_name: fullName,
          email,
          password,
        })
        setSuccess('Your account has been created. You can now sign in.')
        setIsRegister(false)
        setPassword('')
        return
      }

      const response = await axios.post(`${API}/auth/login`, {
        email,
        password,
      })

      const newToken = response.data.access_token
      setToken(newToken)
      localStorage.setItem('token', newToken)
      setPage('dashboard')
    } catch (err: any) {
      const detail = err.response?.data?.detail
      setError(
        typeof detail === 'string'
          ? detail
          : Array.isArray(detail)
            ? detail.map(item => item.msg).filter(Boolean).join('; ') || 'Authentication failed.'
            : 'Authentication failed.'
      )
    }
  }

  async function createTicket(e: React.FormEvent) {
    e.preventDefault()
    try {
      await axios.post(`${API}/tickets`, {
        title,
        description,
        category,
        priority,
      }, { headers })
      setSuccess('Your support ticket was created successfully.')
      setTitle('')
      setDescription('')
      setPage('tickets')
      await loadTickets()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Unable to create ticket.')
    }
  }

  async function openTicketDetails(id: number) {
    setLoading(true)
    setError('')
    try {
      const response = await axios.get(`${API}/tickets/${id}`, { headers })
      setSelectedTicket(response.data)
      setPage('ticket-details')
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Unable to load ticket details.')
    } finally {
      setLoading(false)
    }
  }

  async function updateTicket(id: number, status: string) {
    try {
      await axios.patch(`${API}/tickets/${id}`, { status }, { headers })
      setSuccess(`Ticket #${id} updated successfully.`)
      await loadTickets()
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Unable to update ticket.')
    }
  }

  async function handleAskAI(e: React.FormEvent) {
    e.preventDefault()

    const question = aiQuestion.trim()

    if (!question || aiLoading) return

    setAiError('')
    setAiQuestion('')
    const controller = new AbortController()
    aiRequestController.current = controller
    setAiMessages(previous => [
      ...previous,
      {
        role: 'user',
        content: question,
        sources: [],
        supported: true,
      },
    ])
    setAiLoading(true)

    try {
      const response = await axios.post(
        `${API}/ai/ask`,
        { question },
        { headers, signal: controller.signal }
      )

      if (controller.signal.aborted) return
      setAiMessages(previous => [
        ...previous,
        {
          role: 'assistant',
          content: response.data.answer,
          sources: response.data.sources || [],
          supported: response.data.supported,
        },
      ])
    } catch (err: any) {
      if (controller.signal.aborted) return
      setAiError(
        err.response?.data?.detail ||
        'Unable to contact the AI assistant. Please try again.'
      )
    } finally {
      if (aiRequestController.current === controller) {
        aiRequestController.current = null
        setAiLoading(false)
      }
    }
  }

  if (!token) {
    return (
      <div className="auth-shell">
        <section className="auth-showcase">
          <div className="showcase-glow glow-one" />
          <div className="showcase-glow glow-two" />

          <div className="showcase-brand">
            <div className="showcase-logo"><Headset size={25} /></div>
            <span>Employee<span className="brand-light">Support Hub</span></span>
          </div>

          <div className="showcase-content">
            <span className="showcase-tag"><Sparkles size={14} /> YOUR WORKPLACE, CONNECTED</span>
            <h1>Support that<br />works <span>for you.</span></h1>
            <p className="showcase-description">
              One place for workplace assistance, support requests and the answers you need to do your best work.
            </p>

            <div className="showcase-features">
              <div className="showcase-feature">
                <div className="feature-icon"><Ticket size={19} /></div>
                <div><strong>Effortless support</strong><small>Create and track requests with ease.</small></div>
              </div>
              <div className="showcase-feature">
                <div className="feature-icon"><Zap size={19} /></div>
                <div><strong>Faster resolutions</strong><small>Stay informed at every step.</small></div>
              </div>
              <div className="showcase-feature">
                <div className="feature-icon"><ShieldCheck size={19} /></div>
                <div><strong>One secure workspace</strong><small>Your support information in one place.</small></div>
              </div>
            </div>
          </div>

          <div className="showcase-footer">
            <span>EMPLOYEE EXPERIENCE PLATFORM</span>
            <span>Simple. Secure. Supportive.</span>
          </div>

          <div className="floating-card">
            <div className="floating-card-icon"><CheckCircle size={18} /></div>
            <div><strong>Support made simple</strong><small>Your requests, all in one place.</small></div>
          </div>
        </section>

        <section className="auth-panel">
          <div className="auth-panel-top">
            <span className="secure-label"><ShieldCheck size={15} /> SECURE EMPLOYEE ACCESS</span>
            <span className="help-link"><LifeBuoy size={16} /> Support portal</span>
          </div>

          <div className="auth-form-container">
            <div className="mobile-brand"><div className="showcase-logo"><Headset size={23} /></div><strong>Employee Support Hub</strong></div>

            <span className="form-eyebrow">{isRegister ? 'GET STARTED' : 'WELCOME BACK'}</span>
            <h2>{isRegister ? 'Create your account' : 'Sign in to your workspace'}</h2>
            <p className="form-subtitle">
              {isRegister ? 'Set up your employee account to get started.' : 'Enter your details below to access your support workspace.'}
            </p>

            <form onSubmit={handleAuth} className="premium-form">
              {isRegister && (
                <label>Full name
                  <input value={fullName} onChange={e => setFullName(e.target.value)} required placeholder="Enter your full name" />
                </label>
              )}

              <label>Email address
                <input type="email" value={email} onChange={e => setEmail(e.target.value)} required placeholder="you@company.com" />
              </label>

              <label>Password
                <div className="password-field">
                  <input
                    type={showPassword ? 'text' : 'password'}
                    value={password}
                    onChange={e => setPassword(e.target.value)}
                    required
                    minLength={8}
                    placeholder="Enter your password"
                  />
                  <button type="button" className="password-toggle" onClick={() => setShowPassword(!showPassword)} aria-label={showPassword ? 'Hide password' : 'Show password'}>
                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
              </label>

              {error && <p className="error auth-message">{error}</p>}
              {success && <p className="success auth-message">{success}</p>}

              <button className="premium-submit" type="submit">
                {isRegister ? 'Create account' : 'Sign in to workspace'} <ArrowRight size={18} />
              </button>
            </form>

            <div className="auth-divider"><span>OR</span></div>

            <p className="switch-auth">
              {isRegister ? 'Already have an account?' : "Don't have an account?"}
              <button onClick={() => { setIsRegister(!isRegister); setError(''); setSuccess(''); setShowPassword(false) }}>
                {isRegister ? 'Sign in' : 'Create an account'}
              </button>
            </p>

            <div className="auth-note">
              <ShieldCheck size={16} />
              <span>Your information is protected with secure authentication.</span>
            </div>
          </div>

          <div className="auth-panel-footer">
            <span>© 2026 Employee Support Hub</span>
            <span>Built for better workplace support</span>
          </div>
        </section>
      </div>
    )
  }

  const openCount = tickets.filter(t => t.status === 'open').length
  const progressCount = tickets.filter(t => t.status === 'in_progress').length
  const resolvedCount = tickets.filter(t => t.status === 'resolved' || t.status === 'closed').length
  const highPriorityCount = tickets.filter(t => t.priority === 'high').length

  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><Headset size={24} /></div>
          <div><strong>Support Hub</strong><small>Employee Portal</small></div>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <button className={page === 'dashboard' ? 'nav-item active' : 'nav-item'} onClick={() => setPage('dashboard')}>
          <LayoutDashboard size={19} /> Dashboard
        </button>
        <button className={page === 'tickets' ? 'nav-item active' : 'nav-item'} onClick={() => setPage('tickets')}>
          <Ticket size={19} /> {role === 'admin' ? 'All Tickets' : 'My Tickets'}
        </button>
        <button className={page === 'ai' ? 'nav-item active' : 'nav-item'} onClick={() => setPage('ai')}>
          <Sparkles size={19} /> AI Policy Assistant
        </button>
        {role === 'admin' && (
          <button className={page === 'documents' ? 'nav-item active' : 'nav-item'} onClick={() => setPage('documents')}>
            <FileText size={19} /> Document Management
          </button>
        )}
        {role === 'admin' && (
          <button className={page === 'monitoring' ? 'nav-item active' : 'nav-item'} onClick={() => setPage('monitoring')}>
            <Activity size={19} /> AI Monitoring
          </button>
        )}
        {role !== 'admin' && (
          <button className={page === 'create' ? 'nav-item active' : 'nav-item'} onClick={() => setPage('create')}>
            <PlusCircle size={19} /> Create Ticket
          </button>
        )}

        <div className="sidebar-bottom">
          <div className="profile">
            <div className="avatar"><User size={20} /></div>
            <div><strong>{userName || 'User'}</strong><small>{role}</small></div>
          </div>
          <button className="nav-item logout" onClick={logout}><LogOut size={19} /> Sign out</button>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / </span>
            <strong>{page === 'create' ? 'Create Ticket' : page === 'tickets' ? 'Tickets' : page === 'ai' ? 'AI Policy Assistant' : page === 'documents' ? 'Document Management' : page === 'monitoring' ? 'AI Monitoring' : 'Dashboard'}</strong>
          </div>
          <div className="top-actions">
            <button className="icon-btn" title="Refresh tickets" onClick={() => loadTickets()}><RefreshCw size={19} /></button>
            <Bell size={19} />
            <span className="avatar small-avatar"><User size={17} /></span>
          </div>
        </header>

        <section className="page-content">
          {error && <div className="alert error">{error}</div>}
          {success && <div className="alert success">{success}<button onClick={() => setSuccess('')}>×</button></div>}

          {page === 'dashboard' && (
            <>
              <div className="welcome">
                <div>
                  <span className="eyebrow">EMPLOYEE SUPPORT PORTAL</span>
                  <h1>Hello, {userName || 'there'}</h1>
                  <p>Here's what's happening with your support requests.</p>
                </div>
                <ShieldCheck size={48} />
              </div>

              <div className="stats-grid">
                <div className="stat-card"><div className="stat-icon purple"><Ticket /></div><span>Total tickets</span><strong>{tickets.length}</strong></div>
                <div className="stat-card"><div className="stat-icon orange"><Clock /></div><span>Open tickets</span><strong>{openCount}</strong></div>
                <div className="stat-card"><div className="stat-icon blue"><AlertCircle /></div><span>In progress</span><strong>{progressCount}</strong></div>
                {role === "admin" ? (<div className="stat-card"><div className="stat-icon orange"><AlertCircle /></div><span>High priority</span><strong>{highPriorityCount}</strong></div>) : (<div className="stat-card"><div className="stat-icon green"><CheckCircle /></div><span>Resolved</span><strong>{resolvedCount}</strong></div>)}
              </div>

              <div className="section-heading">
                <div><h2>Recent tickets</h2><p>Your latest support requests</p></div>
                <button className="text-btn" onClick={() => setPage('tickets')}>View all tickets</button>
              </div>

              <TicketTable tickets={tickets.slice(0, 5)} role={role} onUpdate={updateTicket} onOpen={openTicketDetails} />

              <div className="activity-panel">
                <div className="activity-heading">
                  <div>
                    <h2>Recent Activity</h2>
                    <p>Latest updates from your support workspace</p>
                  </div>
                  <Clock size={21} />
                </div>

                {tickets.slice(0, 4).map(ticket => (
                  <div className="activity-item" key={ticket.id}>
                    <div className="activity-dot"><Ticket size={17} /></div>
                    <div className="activity-details">
                      <strong>Ticket #{ticket.id}: {ticket.title}</strong>
                      <span>{ticket.status.replace('_', ' ')} · {ticket.priority} priority</span>
                    </div>
                    <time>{new Date(ticket.created_at).toLocaleDateString()}</time>
                  </div>
                ))}

                {tickets.length === 0 && <p className="activity-empty">No recent activity available.</p>}
              </div>

              {role !== 'admin' && <button className="primary-btn create-action" onClick={() => setPage('create')}><PlusCircle size={18} /> Create new ticket</button>}
            </>
          )}

          {page === 'ticket-details' && selectedTicket && (
            <div className="form-card">
              <div className="section-heading">
                <div>
                  <h1>Ticket Details</h1>
                  <p>Support request #{selectedTicket.id}</p>
                </div>
                <button
                  type="button"
                  className="text-btn"
                  onClick={() => {
                    setSelectedTicket(null)
                    setPage('tickets')
                  }}
                >
                  Back to Tickets
                </button>
              </div>

              <h2>{selectedTicket.title}</h2>
              <p><strong>Description:</strong></p>
              <p>{selectedTicket.description}</p>
              <p><strong>Category:</strong> {selectedTicket.category}</p>
              <p><strong>Priority:</strong> {selectedTicket.priority}</p>
              <p><strong>Status:</strong> {selectedTicket.status.replace('_', ' ')}</p>
              <p><strong>Created:</strong> {new Date(selectedTicket.created_at).toLocaleString()}</p>
            </div>
          )}

          {page === 'tickets' && (
            <>
              <div className="section-heading">
                <div><h1>{role === 'admin' ? 'All Support Tickets' : 'My Tickets'}</h1><p>Track and manage support requests.</p></div>
                <Search size={22} />
              </div>
              {loading ? <p>Loading tickets...</p> : <TicketTable tickets={tickets} role={role} onUpdate={updateTicket} onOpen={openTicketDetails} />}
            </>
          )}

          {page === 'create' && role !== 'admin' && (
            <div className="form-card">
              <h1>Create a support ticket</h1>
              <p>Describe your issue and our support team will assist you.</p>
              <form onSubmit={createTicket}>
                <label>Ticket title
                  <input value={title} onChange={e => setTitle(e.target.value)} minLength={5} maxLength={200} required placeholder="Briefly describe your issue" />
                </label>
                <label>Category
                  <select value={category} onChange={e => setCategory(e.target.value)}>
                    <option>Technical Support</option>
                    <option>HR & Payroll</option>
                    <option>IT Access</option>
                    <option>Facilities</option>
                    <option>Other</option>
                  </select>
                </label>
                <label>Priority
                  <select value={priority} onChange={e => setPriority(e.target.value)}>
                    <option value="low">Low</option>
                    <option value="medium">Medium</option>
                    <option value="high">High</option>
                  </select>
                </label>
                <label>Description
                  <textarea value={description} onChange={e => setDescription(e.target.value)} minLength={10} required rows={5} placeholder="Explain the issue in detail..." />
                </label>
                <button className="primary-btn" type="submit">Submit ticket</button>
              </form>
            </div>
          )}

          {page === 'documents' && role === 'admin' && (
            <div className="documents-page">
              <div className="section-heading document-heading">
                <div>
                  <span className="eyebrow document-eyebrow">KNOWLEDGE BASE</span>
                  <h1>Document Management</h1>
                  <p>Upload policy PDFs and manage documents available to the AI assistant.</p>
                </div>
                <button className="refresh-documents" type="button" onClick={loadDocuments} disabled={documentsLoading}>
                  <RefreshCw size={16} className={documentsLoading ? 'spinning' : ''} /> Refresh
                </button>
              </div>

              <div className="document-layout">
                <form className="document-upload-card" onSubmit={uploadDocument}>
                  <div className="document-card-heading">
                    <div className="document-card-icon"><Upload size={21} /></div>
                    <div>
                      <h2>Upload policy document</h2>
                      <p>PDF files up to 10 MB</p>
                    </div>
                  </div>

                  <label htmlFor="document-title">Document title</label>
                  <input
                    id="document-title"
                    value={documentTitle}
                    onChange={e => setDocumentTitle(e.target.value)}
                    minLength={2}
                    maxLength={200}
                    required
                    placeholder="For example: Employee Leave Policy"
                  />

                  <label htmlFor="document-file">PDF file</label>
                  <div className="document-file-picker">
                    <input
                      id="document-file"
                      type="file"
                      accept=".pdf,application/pdf"
                      onChange={e => setDocumentFile(e.target.files?.[0] || null)}
                      required
                    />
                  </div>

                  {documentFile && (
                    <div className="selected-document">
                      <FileText size={18} />
                      <div>
                        <strong>{documentFile.name}</strong>
                        <span>{formatFileSize(documentFile.size)}</span>
                      </div>
                    </div>
                  )}

                  {documentUploading && (
                    <div className="upload-progress" aria-label="Upload progress">
                      <div className="upload-progress-label">
                        <span>Uploading and indexing...</span>
                        <strong>{uploadProgress}%</strong>
                      </div>
                      <div className="upload-progress-track">
                        <div style={{ width: `${uploadProgress}%` }} />
                      </div>
                    </div>
                  )}

                  <button className="primary-btn document-upload-button" type="submit" disabled={documentUploading}>
                    <Upload size={17} /> {documentUploading ? 'Uploading...' : 'Upload PDF'}
                  </button>
                </form>

                <div className="document-list-card">
                  <div className="document-list-heading">
                    <div>
                      <h2>Uploaded documents</h2>
                      <p>{documents.length} {documents.length === 1 ? 'document' : 'documents'}</p>
                    </div>
                  </div>

                  {documentsLoading ? (
                    <div className="document-loading">Loading documents...</div>
                  ) : documents.length === 0 ? (
                    <div className="empty-state document-empty">
                      <FileText size={38} />
                      <h3>No documents uploaded</h3>
                      <p>Upload the first policy PDF to make it available to the AI assistant.</p>
                    </div>
                  ) : (
                    <div className="table-wrap document-table">
                      <table>
                        <thead>
                          <tr>
                            <th>Document</th>
                            <th>Filename</th>
                            <th>Size</th>
                            <th>Uploaded</th>
                            <th>Status</th>
                          </tr>
                        </thead>
                        <tbody>
                          {documents.map(document => (
                            <tr key={document.id}>
                              <td><strong>{document.title}</strong></td>
                              <td>{document.filename}</td>
                              <td>{formatFileSize(document.file_size)}</td>
                              <td>{new Date(document.created_at).toLocaleString()}</td>
                              <td><span className={`document-status ${document.processing_status}`}>{document.processing_status}</span></td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {page === 'monitoring' && role === 'admin' && (
            <div className="monitoring-page">
              <div className="section-heading monitoring-heading">
                <div>
                  <span className="eyebrow monitoring-eyebrow">OBSERVABILITY</span>
                  <h1>AI Monitoring</h1>
                  <p>Request volume, latency, and provider usage reported by recorded requests.</p>
                </div>
                <button className="refresh-documents" type="button" onClick={loadMonitoring} disabled={monitoringLoading}>
                  <RefreshCw size={16} className={monitoringLoading ? 'spinning' : ''} /> Refresh
                </button>
              </div>

              {monitoringLoading && !monitoring ? (
                <div className="document-list-card document-loading">Loading AI monitoring data...</div>
              ) : monitoring ? (
                <>
                  <div className="monitoring-stats">
                    <div className="monitor-stat-card">
                      <span>Total AI requests</span>
                      <strong>{monitoring.total_requests}</strong>
                    </div>
                    <div className="monitor-stat-card success-stat">
                      <span>Successful</span>
                      <strong>{monitoring.successful_requests}</strong>
                    </div>
                    <div className="monitor-stat-card failure-stat">
                      <span>Failed</span>
                      <strong>{monitoring.failed_requests}</strong>
                    </div>
                    <div className="monitor-stat-card">
                      <span>Average response</span>
                      <strong>{formatMetric(monitoring.average_latency_ms, ' ms')}</strong>
                    </div>
                    <div className="monitor-stat-card">
                      <span>Average retrieval</span>
                      <strong>{formatMetric(monitoring.average_retrieval_duration_ms, ' ms')}</strong>
                    </div>
                    <div className="monitor-stat-card">
                      <span>Provider token usage</span>
                      <strong>{monitoring.token_usage_requests ? `${monitoring.input_tokens ?? 0} in / ${monitoring.output_tokens ?? 0} out` : 'Not reported'}</strong>
                      <small>{monitoring.token_usage_requests} request(s) with usage data</small>
                    </div>
                    <div className="monitor-stat-card">
                      <span>Estimated cost</span>
                      <strong>{monitoring.estimated_cost === null ? 'Not available' : `$${monitoring.estimated_cost.toFixed(6)}`}</strong>
                      <small>{monitoring.cost_requests} request(s) with a configured estimate</small>
                    </div>
                  </div>

                  <div className="monitoring-recent-card">
                    <div className="document-list-heading">
                      <h2>Recent AI activity</h2>
                      <p>Prompts and generated answer text are not stored in monitoring logs.</p>
                    </div>
                    {monitoring.recent_requests.length === 0 ? (
                      <div className="empty-state document-empty">
                        <Activity size={38} />
                        <h3>No AI activity recorded</h3>
                        <p>Requests will appear here after the assistant is used.</p>
                      </div>
                    ) : (
                      <div className="table-wrap document-table">
                        <table>
                          <thead>
                            <tr>
                              <th>Time</th>
                              <th>Model</th>
                              <th>Response</th>
                              <th>Retrieval</th>
                              <th>Usage</th>
                              <th>Status</th>
                            </tr>
                          </thead>
                          <tbody>
                            {monitoring.recent_requests.map(event => (
                              <tr key={event.id}>
                                <td>{new Date(event.created_at).toLocaleString()}</td>
                                <td>{event.model_name}</td>
                                <td>{event.latency_ms} ms</td>
                                <td>{formatMetric(event.retrieval_duration_ms, ' ms')}</td>
                                <td>{event.prompt_tokens === null || event.completion_tokens === null ? 'Not reported' : `${event.prompt_tokens} / ${event.completion_tokens}`}</td>
                                <td><span className={`document-status ${event.success ? 'processed' : 'failed'}`}>{event.success ? 'success' : 'failed'}</span></td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>
                </>
              ) : (
                <div className="empty-state">
                  <Activity size={38} />
                  <h3>Monitoring data unavailable</h3>
                  <p>Retry loading the administrator monitoring endpoint.</p>
                </div>
              )}
            </div>
          )}

          {page === 'ai' && (
            <div className="ai-page">
              <div className="ai-page-heading">
                <div>
                  <span className="eyebrow">KNOWLEDGE ASSISTANT</span>
                  <h1><Sparkles size={25} /> AI Policy Assistant</h1>
                  <p>Ask questions about company policies and get answers based on approved documents.</p>
                </div>
              </div>

              <div className="ai-chat-card">
                <div className="ai-chat-header">
                  <div className="ai-chat-icon"><Sparkles size={21} /></div>
                  <div>
                    <strong>Policy Assistant</strong>
                    <span>Powered by your company policy documents</span>
                  </div>
                  <span className="ai-online">● Ready</span>
                </div>

                <div className="ai-messages">
                  {aiMessages.length === 0 && (
                    <div className="ai-welcome">
                      <Sparkles size={32} />
                      <h2>How can I help you?</h2>
                      <p>Ask me about leave, attendance or other company policies.</p>
                      <div className="ai-suggestions">
                        <button type="button" onClick={() => setAiQuestion('How many casual leave days does an employee receive?')}>
                          How many casual leave days do employees receive?
                        </button>
                        <button type="button" onClick={() => setAiQuestion('Can employees take casual leave during probation?')}>
                          Can I take casual leave during probation?
                        </button>
                        <button type="button" onClick={() => setAiQuestion('Can unused sick leave be carried over?')}>
                          Can unused sick leave be carried over?
                        </button>
                      </div>
                    </div>
                  )}

                  {aiMessages.map((message, index) => (
                    <div className={`ai-message ${message.role}`} key={index}>
                      <div className="ai-message-label">
                        {message.role === 'user' ? 'You' : 'Policy Assistant'}
                      </div>
                      <div className="ai-message-content">{message.content}</div>

                      {message.role === 'assistant' && message.supported && message.sources.length > 0 && (
                        <div className="ai-sources">
                          <strong>Policy sources</strong>
                          {message.sources.map((source, sourceIndex) => (
                            <div className="ai-source" key={sourceIndex}>
                              <span>{source.section}</span>
                              <small>{source.document} · Page {source.page ?? 'N/A'}</small>
                            </div>
                          ))}
                        </div>
                      )}

                      {message.role === 'assistant' && !message.supported && (
                        <div className="ai-no-evidence">No supporting policy source was found.</div>
                      )}
                    </div>
                  ))}

                  {aiLoading && (
                    <div className="ai-message assistant">
                      <div className="ai-message-label">Policy Assistant</div>
                      <div className="ai-typing">Searching policy documents and preparing an answer...</div>
                    </div>
                  )}

                  {aiError && <div className="alert error">{aiError}</div>}
                </div>

                <form className="ai-input-form" onSubmit={handleAskAI}>
                  <input
                    value={aiQuestion}
                    onChange={e => setAiQuestion(e.target.value)}
                    placeholder="Ask a question about company policies..."
                    maxLength={1000}
                    disabled={aiLoading}
                    aria-label="Ask a company policy question"
                  />
                  <button type="submit" disabled={aiLoading || !aiQuestion.trim()}>
                    {aiLoading ? 'Sending...' : 'Send'} <ArrowRight size={17} />
                  </button>
                </form>

                <p className="ai-disclaimer">Answers are generated from indexed policy documents. Verify important decisions with HR.</p>
              </div>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

function formatFileSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function formatMetric(value: number | null, suffix: string) {
  return value === null ? 'Not available' : `${value}${suffix}`
}

function TicketTable({ tickets, role, onUpdate, onOpen }: {
  tickets: TicketType[]
  role: string
  onUpdate: (id: number, status: string) => void
  onOpen: (id: number) => void
}) {
  if (!tickets.length) return <div className="empty-state"><Ticket size={35} /><h3>No tickets yet</h3><p>Your support requests will appear here.</p></div>

  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>Ticket</th><th>Category</th><th>Priority</th><th>Status</th><th>Created</th>{role === 'admin' && <th>Action</th>}</tr></thead>
        <tbody>
          {tickets.map(ticket => (
            <tr key={ticket.id}>
              <td><button type="button" className="ticket-title-btn" onClick={() => onOpen(ticket.id)}>#{ticket.id} {ticket.title}</button></td>
              <td>{ticket.category}</td>
              <td><span className={`priority ${ticket.priority}`}>{ticket.priority}</span></td>
              <td><span className={`status ${ticket.status}`}>{ticket.status.replace('_', ' ')}</span></td>
              <td>{new Date(ticket.created_at).toLocaleDateString()}</td>
              {role === 'admin' && <td><select value={ticket.status} onChange={e => onUpdate(ticket.id, e.target.value)}><option value="open">Open</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option><option value="closed">Closed</option></select></td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default App








