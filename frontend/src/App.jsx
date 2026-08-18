import { useState } from 'react'
import './App.css'
import Dashboard from './Dashboard'

const GATEWAY_URL = 'http://localhost:8000'

function App() {
  const [view, setView] = useState('register')
  const [formData, setFormData] = useState({
    company_name: '',
    email: '',
    plan: 'free',
  })
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const [copied, setCopied] = useState(false)

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await fetch(`${GATEWAY_URL}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(formData),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Registration failed')
      }

      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(result.api_key)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="page">
      <svg className="doodle star1" viewBox="0 0 40 40" width="40" height="40">
        <path d="M20 2 L23 17 L38 20 L23 23 L20 38 L17 23 L2 20 L17 17 Z" fill="none" stroke="#C1502E" strokeWidth="2" strokeLinejoin="round" />
      </svg>
      <svg className="doodle arrow1" viewBox="0 0 100 60" width="100" height="60">
        <path d="M5 30 Q40 5 70 30 Q75 32 68 28" fill="none" stroke="#2E6B65" strokeWidth="2.5" strokeLinecap="round" />
        <path d="M62 20 L70 30 L58 34" fill="none" stroke="#2E6B65" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      <svg className="doodle scribble1" viewBox="0 0 60 20" width="60" height="20">
        <path d="M2 10 Q10 2 18 10 T34 10 T50 10 T58 10" fill="none" stroke="#E3A72E" strokeWidth="2.5" strokeLinecap="round" />
      </svg>

      <div className="tabs">
        <button
          className={view === 'register' ? 'tab active' : 'tab'}
          onClick={() => setView('register')}
        >
          register
        </button>
        <button
          className={view === 'dashboard' ? 'tab active' : 'tab'}
          onClick={() => setView('dashboard')}
        >
          dashboard
        </button>
      </div>

      {view === 'register' && (
        <div className="card">
          <div className="eyebrow">✎ api gateway</div>
          <h1>Get your API key</h1>
          <p className="subtitle">One key, three services, zero config.</p>

          {!result && (
            <form onSubmit={handleSubmit}>
              <div className="field">
                <label htmlFor="company_name">company name</label>
                <input
                  id="company_name"
                  type="text"
                  name="company_name"
                  placeholder="Acme Inc."
                  value={formData.company_name}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="field">
                <label htmlFor="email">email</label>
                <input
                  id="email"
                  type="email"
                  name="email"
                  placeholder="you@acme.com"
                  value={formData.email}
                  onChange={handleChange}
                  required
                />
              </div>

              <div className="field">
                <label htmlFor="plan">plan</label>
                <select id="plan" name="plan" value={formData.plan} onChange={handleChange}>
                  <option value="free">free — 10 req/min</option>
                  <option value="premium">premium — 100 req/min</option>
                </select>
              </div>

              <button type="submit" disabled={loading}>
                {loading ? 'registering…' : 'register →'}
              </button>

              {error && <p className="error">✗ {error}</p>}
            </form>
          )}

          {result && (
            <div className="result">
              <p className="stamp">✓ registered!</p>
              <p className="line"><span className="key-label">company</span> {result.company_name}</p>
              <p className="line"><span className="key-label">plan</span> {result.plan}</p>
              <p className="line"><span className="key-label">rate limit</span> {result.requests_per_minute} req/min</p>

              <div className="key-box" onClick={handleCopy}>
                <code>{result.api_key}</code>
                <span className="copy-hint">{copied ? 'copied!' : 'click to copy'}</span>
              </div>
              <p className="warn">⚠ this key won't be shown again — save it now.</p>
            </div>
          )}
        </div>
      )}

      {view === 'dashboard' && <Dashboard gatewayUrl={GATEWAY_URL} />}
    </div>
  )
}

export default App