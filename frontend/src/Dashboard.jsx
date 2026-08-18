import { useState } from 'react'

function Dashboard({ gatewayUrl }) {
  const [apiKey, setApiKey] = useState('')
  const [submittedKey, setSubmittedKey] = useState(null)
  const [summary, setSummary] = useState(null)
  const [topUsers, setTopUsers] = useState(null)
  const [endpointStats, setEndpointStats] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const fetchAll = async (key) => {
    setLoading(true)
    setError(null)

    try {
      const headers = { 'x-api-key': key }

      const [summaryRes, topUsersRes, endpointRes] = await Promise.all([
        fetch(`${gatewayUrl}/analytics/summary`, { headers }),
        fetch(`${gatewayUrl}/analytics/top-users`, { headers }),
        fetch(`${gatewayUrl}/analytics/endpoint-stats`, { headers }),
      ])

      if (!summaryRes.ok) {
        const data = await summaryRes.json()
        throw new Error(data.detail || 'Invalid API key')
      }

      setSummary(await summaryRes.json())
      setTopUsers(await topUsersRes.json())
      setEndpointStats(await endpointRes.json())
      setSubmittedKey(key)
    } catch (err) {
      setError(err.message)
      setSubmittedKey(null)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    fetchAll(apiKey)
  }

  const handleRefresh = () => {
    if (submittedKey) fetchAll(submittedKey)
  }

  return (
    <div className="card dashboard-card">
      <div className="eyebrow">✎ your usage</div>
      <h1>Dashboard</h1>
      <p className="subtitle">Paste your key to see how your traffic's doing.</p>

      {!submittedKey && (
        <form onSubmit={handleSubmit}>
          <div className="field">
            <label htmlFor="api_key">api key</label>
            <input
              id="api_key"
              type="text"
              placeholder="paste your key here"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              required
            />
          </div>
          <button type="submit" disabled={loading}>
            {loading ? 'loading…' : 'view stats →'}
          </button>
          {error && <p className="error">✗ {error}</p>}
        </form>
      )}

      {submittedKey && summary && (
        <div className="result">
          <div className="dash-header">
            <p className="stamp">✓ connected</p>
            <button className="refresh-btn" onClick={handleRefresh} disabled={loading}>
              {loading ? '…' : '↻ refresh'}
            </button>
          </div>

          <div className="stat-grid">
            <div className="stat-box">
              <span className="stat-value">{summary.total_requests}</span>
              <span className="stat-label">total requests</span>
            </div>
            <div className="stat-box">
              <span className="stat-value">{summary.successful}</span>
              <span className="stat-label">successful</span>
            </div>
            <div className="stat-box">
              <span className="stat-value">{summary.rate_limited}</span>
              <span className="stat-label">rate limited</span>
            </div>
            <div className="stat-box">
              <span className="stat-value">{summary.success_rate}</span>
              <span className="stat-label">success rate</span>
            </div>
          </div>

          {endpointStats && endpointStats.length > 0 && (
            <>
              <p className="section-label">endpoint stats</p>
              <div className="list-box">
                {endpointStats.map((e, i) => (
                  <div className="list-row" key={i}>
                    <span>{e.endpoint}</span>
                    <span className="list-value">{e.total_requests}</span>
                  </div>
                ))}
              </div>
            </>
          )}

          {topUsers && topUsers.length > 0 && (
            <>
              <p className="section-label">top users</p>
              <div className="list-box">
                {topUsers.map((u, i) => (
                  <div className="list-row" key={i}>
                    <span>{u.api_key.slice(0, 12)}…</span>
                    <span className="list-value">{u.total_requests}</span>
                  </div>
                ))}
              </div>
            </>
          )}

          <button className="switch-key-btn" onClick={() => setSubmittedKey(null)}>
            use a different key
          </button>
        </div>
      )}
    </div>
  )
}

export default Dashboard