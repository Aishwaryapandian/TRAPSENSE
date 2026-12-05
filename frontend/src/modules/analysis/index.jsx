import React, { useState, useCallback } from 'react';
import { runAnalysis, getAnalysisProfiles } from '../../api/analysis';

/**
 * Attacker Behavior Analysis Module.
 *
 * Displays attacker behavior profiles computed from real captured decoy
 * interaction data. Allows the user to trigger a fresh analysis run and
 * browse classified attacker sessions with transparent rule-based evidence.
 */
export function AnalysisModule() {
  const [profiles, setProfiles] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [runResult, setRunResult] = useState(null);
  const [error, setError] = useState(null);
  const [expandedIp, setExpandedIp] = useState(null);

  const fetchProfiles = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getAnalysisProfiles({ limit: 100 });
      setProfiles(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  const handleRunAnalysis = useCallback(async () => {
    setLoading(true);
    setError(null);
    setRunResult(null);
    try {
      const result = await runAnalysis();
      setRunResult(result);
      await fetchProfiles();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [fetchProfiles]);

  const toggleExpand = (ip) => {
    setExpandedIp(expandedIp === ip ? null : ip);
  };

  const categoryColor = (category) => {
    const colors = {
      'Reconnaissance': '#3b82f6',
      'Credential Discovery': '#ef4444',
      'Sensitive File Discovery': '#f59e0b',
      'Web Enumeration': '#8b5cf6',
      'Repeated Probing': '#10b981',
    };
    return colors[category] || '#6b7280';
  };

  return (
    <div className="module-container">
      <div className="module-header">
        <h2>Attacker Behavior Analysis</h2>
        <p className="module-desc">
          Rule-based behavioral classification of attacker sessions from captured decoy interaction data.
        </p>
      </div>

      {/* Controls */}
      <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
        <button
          className="btn-primary"
          onClick={handleRunAnalysis}
          disabled={loading}
          style={{
            padding: '0.5rem 1.25rem',
            borderRadius: '6px',
            border: 'none',
            background: loading ? '#6b7280' : '#3b82f6',
            color: '#fff',
            cursor: loading ? 'not-allowed' : 'pointer',
            fontWeight: 600,
          }}
        >
          {loading ? 'Analyzing…' : 'Run Analysis'}
        </button>
        <button
          onClick={fetchProfiles}
          disabled={loading}
          style={{
            padding: '0.5rem 1.25rem',
            borderRadius: '6px',
            border: '1px solid var(--border-color, #e5e7eb)',
            background: 'transparent',
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          Refresh Profiles
        </button>
      </div>

      {/* Run result banner */}
      {runResult && (
        <div style={{
          background: '#f0fdf4', border: '1px solid #86efac', borderRadius: '6px',
          padding: '0.75rem 1rem', marginBottom: '1rem', color: '#166534',
        }}>
          Analysis complete — {runResult.source_ips_processed} IPs processed,{' '}
          {runResult.profiles_created} created, {runResult.profiles_updated} updated.
        </div>
      )}

      {/* Error */}
      {error && (
        <div style={{
          background: '#fef2f2', border: '1px solid #fca5a5', borderRadius: '6px',
          padding: '0.75rem 1rem', marginBottom: '1rem', color: '#991b1b',
        }}>
          {error}
        </div>
      )}

      {/* Profiles table */}
      {profiles.length === 0 && !loading ? (
        <div className="empty-state-card">
          <h3>No Profiles Yet</h3>
          <p>
            Click <strong>Run Analysis</strong> to classify captured decoy interactions into attacker behavior profiles.
          </p>
          <span className="badge-outline">Subsystem: app.services.analysis</span>
        </div>
      ) : (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid var(--border-color, #e5e7eb)', textAlign: 'left' }}>
                <th style={{ padding: '0.5rem' }}>Source IP</th>
                <th style={{ padding: '0.5rem' }}>Requests</th>
                <th style={{ padding: '0.5rem' }}>Unique Paths</th>
                <th style={{ padding: '0.5rem' }}>Duration</th>
                <th style={{ padding: '0.5rem' }}>Freq (req/min)</th>
                <th style={{ padding: '0.5rem' }}>Sensitive Hits</th>
                <th style={{ padding: '0.5rem' }}>Repetition</th>
                <th style={{ padding: '0.5rem' }}>Categories</th>
              </tr>
            </thead>
            <tbody>
              {profiles.map((p) => (
                <React.Fragment key={p.source_ip}>
                  <tr
                    onClick={() => toggleExpand(p.source_ip)}
                    style={{
                      borderBottom: '1px solid var(--border-color, #e5e7eb)',
                      cursor: 'pointer',
                      background: expandedIp === p.source_ip ? 'var(--hover-bg, #f9fafb)' : 'transparent',
                    }}
                  >
                    <td style={{ padding: '0.5rem', fontFamily: 'monospace', fontWeight: 600 }}>
                      {p.source_ip}
                    </td>
                    <td style={{ padding: '0.5rem' }}>{p.total_requests}</td>
                    <td style={{ padding: '0.5rem' }}>{p.unique_paths}</td>
                    <td style={{ padding: '0.5rem' }}>{p.duration_seconds.toFixed(1)}s</td>
                    <td style={{ padding: '0.5rem' }}>{p.request_frequency_per_min.toFixed(2)}</td>
                    <td style={{ padding: '0.5rem' }}>{p.sensitive_path_attempts}</td>
                    <td style={{ padding: '0.5rem' }}>{(p.repetition_ratio * 100).toFixed(1)}%</td>
                    <td style={{ padding: '0.5rem' }}>
                      <div style={{ display: 'flex', gap: '0.25rem', flexWrap: 'wrap' }}>
                        {(p.classified_categories || []).map((cat) => (
                          <span
                            key={cat}
                            style={{
                              display: 'inline-block',
                              padding: '0.15rem 0.5rem',
                              borderRadius: '9999px',
                              fontSize: '0.75rem',
                              fontWeight: 600,
                              color: '#fff',
                              background: categoryColor(cat),
                            }}
                          >
                            {cat}
                          </span>
                        ))}
                      </div>
                    </td>
                  </tr>

                  {/* Expanded detail row */}
                  {expandedIp === p.source_ip && (
                    <tr>
                      <td colSpan={8} style={{ padding: '1rem', background: 'var(--hover-bg, #f9fafb)' }}>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                          <div>
                            <strong>Session Timeline</strong>
                            <div style={{ fontSize: '0.8rem', color: '#6b7280', marginTop: '0.25rem' }}>
                              First seen: {new Date(p.first_seen).toLocaleString()}<br />
                              Last seen: {new Date(p.last_seen).toLocaleString()}<br />
                              Updated: {new Date(p.updated_at).toLocaleString()}
                            </div>
                          </div>
                          <div>
                            <strong>Classification Rules Applied</strong>
                            {p.classification_details?.rules_evaluated && (
                              <ul style={{ fontSize: '0.8rem', margin: '0.25rem 0', paddingLeft: '1.25rem' }}>
                                {Object.entries(p.classification_details.rules_evaluated).map(([name, info]) => (
                                  <li key={name} style={{ marginBottom: '0.25rem' }}>
                                    <span style={{ color: info.triggered ? '#16a34a' : '#9ca3af' }}>
                                      {info.triggered ? '✓' : '✗'}
                                    </span>{' '}
                                    <strong>{name}</strong>: {info.rule}
                                    {info.triggered && info.evidence?.length > 0 && (
                                      <div style={{ color: '#6b7280', fontStyle: 'italic', marginLeft: '1rem' }}>
                                        Evidence: {info.evidence.slice(0, 5).join(', ')}
                                        {info.evidence.length > 5 ? ` (+${info.evidence.length - 5} more)` : ''}
                                      </div>
                                    )}
                                  </li>
                                ))}
                              </ul>
                            )}
                          </div>
                        </div>
                        {/* Top paths */}
                        {p.classification_details?.top_paths?.length > 0 && (
                          <div style={{ marginTop: '0.75rem' }}>
                            <strong>Top Requested Paths</strong>
                            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginTop: '0.25rem' }}>
                              {p.classification_details.top_paths.map((tp, i) => (
                                <span
                                  key={i}
                                  style={{
                                    fontFamily: 'monospace', fontSize: '0.75rem',
                                    background: '#e5e7eb', padding: '0.15rem 0.5rem',
                                    borderRadius: '4px',
                                  }}
                                >
                                  {tp.path} (×{tp.count})
                                </span>
                              ))}
                            </div>
                          </div>
                        )}
                      </td>
                    </tr>
                  )}
                </React.Fragment>
              ))}
            </tbody>
          </table>
          <div style={{ fontSize: '0.8rem', color: '#6b7280', marginTop: '0.5rem' }}>
            Showing {profiles.length} of {total} profile(s).
          </div>
        </div>
      )}
    </div>
  );
}
