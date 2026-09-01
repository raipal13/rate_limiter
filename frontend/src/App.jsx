import { useState } from 'react'
import './App.css'
import Dashboard from './Dashboard'

const GATEWAY_URL = 'http://localhost:8000'

function App() {
  const [view, setView] = useState('signup') // 'signup' | 'login' | 'dashboard'
  const [formData, setFormData] = useState({
    company_name: '',
    email: '',
    password: '',
  })
  const [sessionToken, setSessionToken] = useState(null)
  const [user, setUser] = useState(null) // { email, company_name?, is_admin? }
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value })
  }

  // shared helper — both signup's auto-login and the plain login tab hit this
  const loginRequest = async (email, password) => {
    const res = await fetch(`${GATEWAY_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    })
    const data = await res.json()
    if (!res.ok) {
      throw new Error(data.detail || 'Login failed')
    }
    return data.session_token
  }

  const handleSignup = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    try {
      const signupRes = await fetch(`${GATEWAY_URL}/auth/signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: formData.email,
          password: formData.password,
          company_name: formData.company_name,
        }),
      })

      const signupData = await signupRes.json()
      if (!signupRes.ok) {
        throw new Error(signupData.detail || 'Signup failed')
      }

      const token = await loginRequest(formData.email, formData.password)

      setSessionToken(token)
      setUser({ email: formData.email, company_name: formData.company_name })
      setView('dashboard')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleLogin = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)

    try {
      const token = await loginRequest(formData.email, formData.password)
      setSessionToken(token)
      setUser({ email: formData.email }) // company_name/is_admin unknown until a /me endpoint exists
      setView('dashboard')
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    setSessionToken(null)
    setUser(null)
    setFormData({ company_name: '', email: '', password: '' })
    setView('login')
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

      {!sessionToken && (
        <div className="tabs">
          <button
            className={view === 'signup' ? 'tab active' : 'tab'}
            onClick={() => { setView('signup'); setError(null) }}
          >
            sign up
          </button>
          <button
            className={view === 'login' ? 'tab active' : 'tab'}
            onClick={() => { setView('login'); setError(null) }}
          >
            log in
          </button>
        </div>
      )}

      {view === 'signup' && !sessionToken && (
        <div className="card">
          <div className="eyebrow">✎ api gateway</div>
          <h1>Create your account</h1>
          <p className="subtitle">One account, three services, zero config.</p>

          <form onSubmit={handleSignup}>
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
              <label htmlFor="password">password</label>
              <input
                id="password"
                type="password"
                name="password"
                placeholder="••••••••"
                value={formData.password}
                onChange={handleChange}
                required
              />
            </div>

            <button type="submit" disabled={loading}>
              {loading ? 'creating account…' : 'sign up →'}
            </button>

            {error && <p className="error">✗ {error}</p>}
          </form>
        </div>
      )}

      {view === 'login' && !sessionToken && (
        <div className="card">
          <div className="eyebrow">✎ api gateway</div>
          <h1>Welcome back</h1>
          <p className="subtitle">Log in to manage your keys and usage.</p>

          <form onSubmit={handleLogin}>
            <div className="field">
              <label htmlFor="login_email">email</label>
              <input
                id="login_email"
                type="email"
                name="email"
                placeholder="you@acme.com"
                value={formData.email}
                onChange={handleChange}
                required
              />
            </div>

            <div className="field">
              <label htmlFor="login_password">password</label>
              <input
                id="login_password"
                type="password"
                name="password"
                placeholder="••••••••"
                value={formData.password}
                onChange={handleChange}
                required
              />
            </div>

            <button type="submit" disabled={loading}>
              {loading ? 'logging in…' : 'log in →'}
            </button>

            {error && <p className="error">✗ {error}</p>}
          </form>
        </div>
      )}

      {view === 'dashboard' && sessionToken && (
        <Dashboard
          gatewayUrl={GATEWAY_URL}
          sessionToken={sessionToken}
          user={user}
          onLogout={handleLogout}
        />
      )}
    </div>
  )
}

export default App