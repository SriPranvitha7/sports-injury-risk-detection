import React, { useState } from 'react';
import axios from 'axios';

function DashboardPage() {
  const [username, setUsername] = useState('');
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchDashboard = async () => {
    if (!username) {
      setError('Please enter a username');
      return;
    }
    try {
      setLoading(true);
      setError('');
      const response = await axios.get(
        `http://127.0.0.1:8000/api/dashboard/athlete/${username}`
      );
      setDashboard(response.data.dashboard);
      setLoading(false);
    } catch (err) {
      setLoading(false);
      setError('Athlete not found. Please check the username.');
    }
  };

  const riskColor = {
    'HIGH': '#dc2626',
    'MEDIUM': '#d97706',
    'LOW': '#16a34a',
    'Unknown': '#6b7280',
    'No data': '#6b7280'
  };

  const trendIcon = {
    'improving': '📈 Improving',
    'worsening': '📉 Worsening',
    'stable': '➡️ Stable'
  };

  const alertBg = {
    'danger': '#fef2f2',
    'warning': '#fffbeb',
    'success': '#f0fdf4'
  };

  const alertBorder = {
    'danger': '#dc2626',
    'warning': '#d97706',
    'success': '#16a34a'
  };

  return (
    <div style={{ maxWidth: '750px', margin: '0 auto', padding: '20px' }}>
      <h2 style={{ color: '#1e429f', marginBottom: '6px' }}>
        Athlete Intelligence Dashboard
      </h2>
      <p style={{ color: '#6b7280', fontSize: '13px', marginBottom: '20px' }}>
        View risk trends, alerts and recommendations for any athlete
      </p>

      {/* Search */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '24px' }}>
        <input
          type="text"
          placeholder="Enter athlete username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          style={{ flex: 1, padding: '10px', borderRadius: '8px', border: '1px solid #d1d5db', fontSize: '14px' }}
        />
        <button
          onClick={fetchDashboard}
          style={{ padding: '10px 20px', backgroundColor: '#1e429f', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontSize: '14px' }}
        >
          {loading ? 'Loading...' : 'View Dashboard'}
        </button>
      </div>

      {error && <p style={{ color: '#dc2626', fontSize: '13px' }}>{error}</p>}

      {dashboard && (
        <div>

          {/* Athlete Info Card */}
          <div style={{ backgroundColor: '#f0f9ff', border: '1px solid #bae6fd', borderRadius: '12px', padding: '16px', marginBottom: '16px' }}>
            <h3 style={{ color: '#1e429f', margin: '0 0 10px', fontSize: '16px' }}>
              Athlete Profile
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '13px', color: '#374151' }}>
              <span><strong>Username:</strong> {dashboard.athlete_info.username}</span>
              <span><strong>Sport:</strong> {dashboard.athlete_info.sport_type}</span>
              <span><strong>Position:</strong> {dashboard.athlete_info.position}</span>
              <span><strong>Age:</strong> {dashboard.athlete_info.age}</span>
              <span><strong>Training Load:</strong> {dashboard.athlete_info.training_load}</span>
            </div>
          </div>

          {/* Risk Summary Cards */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px', marginBottom: '16px' }}>
            <div style={{ backgroundColor: '#f9fafb', border: '1px solid #e5e7eb', borderRadius: '10px', padding: '14px', textAlign: 'center' }}>
              <p style={{ fontSize: '11px', color: '#6b7280', margin: '0 0 4px' }}>Latest Risk Score</p>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: riskColor[dashboard.risk_summary.latest_risk_level] || '#374151', margin: 0 }}>
                {dashboard.risk_summary.latest_risk_score}
              </p>
              <p style={{ fontSize: '11px', color: riskColor[dashboard.risk_summary.latest_risk_level], margin: '4px 0 0', fontWeight: '600' }}>
                {dashboard.risk_summary.latest_risk_level}
              </p>
            </div>
            <div style={{ backgroundColor: '#f9fafb', border: '1px solid #e5e7eb', borderRadius: '10px', padding: '14px', textAlign: 'center' }}>
              <p style={{ fontSize: '11px', color: '#6b7280', margin: '0 0 4px' }}>Average Risk</p>
              <p style={{ fontSize: '24px', fontWeight: 'bold', color: '#374151', margin: 0 }}>
                {dashboard.risk_summary.average_risk_score}
              </p>
              <p style={{ fontSize: '11px', color: '#6b7280', margin: '4px 0 0' }}>
                across {dashboard.risk_summary.total_sessions_analyzed} sessions
              </p>
            </div>
            <div style={{ backgroundColor: '#f9fafb', border: '1px solid #e5e7eb', borderRadius: '10px', padding: '14px', textAlign: 'center' }}>
              <p style={{ fontSize: '11px', color: '#6b7280', margin: '0 0 4px' }}>Trend</p>
              <p style={{ fontSize: '16px', fontWeight: 'bold', color: '#374151', margin: 0 }}>
                {trendIcon[dashboard.risk_summary.trend] || '➡️ Stable'}
              </p>
            </div>
          </div>

          {/* Alerts */}
          {dashboard.alerts && dashboard.alerts.length > 0 && (
            <div style={{ marginBottom: '16px' }}>
              <h3 style={{ color: '#1e429f', fontSize: '15px', marginBottom: '10px' }}>Alerts</h3>
              {dashboard.alerts.map((alert, i) => (
                <div key={i} style={{
                  backgroundColor: alertBg[alert.type] || '#f9fafb',
                  border: `1px solid ${alertBorder[alert.type] || '#d1d5db'}`,
                  borderRadius: '8px',
                  padding: '12px',
                  marginBottom: '8px'
                }}>
                  <p style={{ fontWeight: '600', fontSize: '13px', color: '#374151', margin: '0 0 4px' }}>
                    {alert.title}
                  </p>
                  <p style={{ fontSize: '12px', color: '#6b7280', margin: 0 }}>{alert.message}</p>
                </div>
              ))}
            </div>
          )}

          {/* Recommendations */}
          {dashboard.latest_recommendations && (
            <div style={{ backgroundColor: '#f0fdf4', border: '1px solid #bbf7d0', borderRadius: '12px', padding: '16px' }}>
              <h3 style={{ color: '#166534', fontSize: '15px', marginBottom: '10px' }}>
                Recommendations
              </h3>
              <p style={{ fontSize: '13px', color: '#374151', marginBottom: '12px' }}>
                {dashboard.latest_recommendations.overall_advice}
              </p>
              {dashboard.latest_recommendations.joint_recommendations &&
                dashboard.latest_recommendations.joint_recommendations.map((rec, i) => (
                  <div key={i} style={{ backgroundColor: 'white', borderRadius: '8px', padding: '12px', marginBottom: '8px', border: '1px solid #d1fae5' }}>
                    <p style={{ fontWeight: '600', fontSize: '13px', color: '#1e429f', margin: '0 0 8px' }}>
                      {rec.joint.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())} — {rec.risk_level} Risk
                    </p>
                    <p style={{ fontSize: '12px', color: '#374151', margin: '0 0 6px' }}>{rec.immediate_advice}</p>
                    {rec.exercises && rec.exercises.map((ex, j) => (
                      <div key={j} style={{ fontSize: '12px', color: '#6b7280', marginBottom: '4px', paddingLeft: '10px', borderLeft: '2px solid #bbf7d0' }}>
                        <strong>{ex.name}</strong> — {ex.sets} sets × {ex.reps}. {ex.purpose}
                      </div>
                    ))}
                  </div>
                ))
              }
            </div>
          )}

        </div>
      )}
    </div>
  );
}

export default DashboardPage;