
import React, { useState, useEffect } from 'react';
import { Play, Square, RefreshCw, Radio } from 'lucide-react';
import {
  getDecoyStatus,
  getDecoyInteractions,
  startDecoy,
  stopDecoy,
} from '../../api/decoys';

const DECOY_HOST = import.meta.env.VITE_DECOY_HOST || '127.0.0.1';
const DECOY_PORT = 8080;

export function DecoysModule() {
  const [status, setStatus] = useState(null);
  const [interactions, setInteractions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [actionInProgress, setActionInProgress] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    try {
      setError(null);

      const [statusRes, interactionsRes] = await Promise.all([
        getDecoyStatus(),
        getDecoyInteractions({ limit: 50 }),
      ]);

      setStatus(statusRes);
      setInteractions(interactionsRes.items || []);
    } catch (err) {
      setError(err.message || 'Failed to communicate with decoy API');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 10000);

    return () => clearInterval(interval);
  }, []);

  const handleStart = async () => {
    setActionInProgress(true);
    setError(null);

    try {
      const result = await startDecoy({
        host: DECOY_HOST,
        port: DECOY_PORT,
      });

      setStatus(result);
      await fetchData();
    } catch (err) {
      setError(`Failed to start decoy: ${err.message}`);
    } finally {
      setActionInProgress(false);
    }
  };

  const handleStop = async () => {
    setActionInProgress(true);
    setError(null);

    try {
      await stopDecoy();
      await fetchData();
    } catch (err) {
      setError(`Failed to stop decoy: ${err.message}`);
    } finally {
      setActionInProgress(false);
    }
  };

  const listenerAddress = status
    ? `${status.host}:${status.port}`
    : `${DECOY_HOST}:${DECOY_PORT}`;

  return (
    <div className="module-container">
      <div className="module-header">
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'flex-start',
          }}
        >
          <div>
            <h2>Isolated HTTP Decoy Service</h2>
            <p className="module-desc">
              Monitors HTTP requests through an isolated decoy listener.
              Records request telemetry without executing commands.
              Configured lab endpoint: {DECOY_HOST}:{DECOY_PORT}.
            </p>
          </div>

          <button
            onClick={fetchData}
            disabled={loading || actionInProgress}
            className="nav-item"
            style={{
              width: 'auto',
              padding: '6px 12px',
              background: 'var(--bg-card)',
              border: '1px solid var(--border-color)',
            }}
            title="Refresh"
          >
            <RefreshCw size={14} />
            <span>Refresh</span>
          </button>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          style={{
            padding: '12px 16px',
            marginBottom: '1.5rem',
            background: 'rgba(239, 68, 68, 0.1)',
            border: '1px solid rgba(239, 68, 68, 0.3)',
            borderRadius: '6px',
            color: '#f87171',
            fontSize: '0.875rem',
          }}
        >
          {error}
        </div>
      )}

      <div className="grid-cards" style={{ marginBottom: '1.5rem' }}>
        <div className="card">
          <div className="card-title">Decoy Listener State</div>

          <div
            className="card-value"
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
            }}
          >
            <Radio
              size={20}
              color={status?.is_running ? '#10b981' : '#6b7280'}
            />

            <span
              style={{
                color: status?.is_running ? '#34d399' : '#9ca3af',
              }}
            >
              {status?.is_running ? 'LISTENING' : 'STOPPED'}
            </span>
          </div>

          <div className="card-foot">
            Binding: {listenerAddress}
          </div>
        </div>

        <div className="card">
          <div className="card-title">Primary Decoy Interactions</div>

          <div className="card-value text-accent">
            {status?.total_recorded_interactions ?? 0}
          </div>

          <div className="card-foot">
            Count for http-decoy-primary
          </div>
        </div>

        <div
          className="card"
          style={{
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'center',
          }}
        >
          <div className="card-title">Service Controls</div>

          <div
            style={{
              display: 'flex',
              gap: '10px',
              marginTop: '4px',
            }}
          >
            {status?.is_running ? (
              <button
                onClick={handleStop}
                disabled={actionInProgress}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '8px 14px',
                  borderRadius: '6px',
                  background: 'rgba(239, 68, 68, 0.2)',
                  color: '#f87171',
                  border: '1px solid rgba(239, 68, 68, 0.4)',
                  cursor: 'pointer',
                  fontSize: '0.85rem',
                  fontWeight: 600,
                }}
              >
                <Square size={14} />
                <span>Stop Decoy</span>
              </button>
            ) : (
              <button
                onClick={handleStart}
                disabled={actionInProgress || loading}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '8px 14px',
                  borderRadius: '6px',
                  background: 'rgba(16, 185, 129, 0.2)',
                  color: '#34d399',
                  border: '1px solid rgba(16, 185, 129, 0.4)',
                  cursor: 'pointer',
                  fontSize: '0.85rem',
                  fontWeight: 600,
                }}
              >
                <Play size={14} />
                <span>Start Decoy</span>
              </button>
            )}
          </div>
        </div>
      </div>

      <div className="card" style={{ padding: '1.25rem' }}>
        <h3
          style={{
            fontSize: '1rem',
            fontWeight: 600,
            marginBottom: '1rem',
            color: 'var(--text-primary)',
          }}
        >
          All Captured Request Telemetry
        </h3>

        {loading && interactions.length === 0 ? (
          <p>Loading captured interactions...</p>
        ) : interactions.length === 0 ? (
          <div
            style={{
              textAlign: 'center',
              padding: '2rem 1rem',
              color: 'var(--text-secondary)',
              fontSize: '0.9rem',
            }}
          >
            No interactions recorded yet. Requests to
            {' '}http://{listenerAddress}/ will appear here.
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table
              style={{
                width: '100%',
                borderCollapse: 'collapse',
                fontSize: '0.85rem',
                textAlign: 'left',
              }}
            >
              <thead>
                <tr
                  style={{
                    borderBottom: '1px solid var(--border-color)',
                    color: 'var(--text-muted)',
                  }}
                >
                  <th style={{ padding: '8px 12px' }}>Timestamp (UTC)</th>
                  <th style={{ padding: '8px 12px' }}>Source</th>
                  <th style={{ padding: '8px 12px' }}>Method</th>
                  <th style={{ padding: '8px 12px' }}>Requested Path</th>
                  <th style={{ padding: '8px 12px' }}>User Agent</th>
                  <th style={{ padding: '8px 12px' }}>Status</th>
                </tr>
              </thead>

              <tbody>
                {interactions.map((item) => (
                  <tr
                    key={item.id}
                    style={{
                      borderBottom: '1px solid rgba(55, 65, 81, 0.5)',
                    }}
                  >
                    <td
                      style={{
                        padding: '8px 12px',
                        color: 'var(--text-secondary)',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {new Date(item.timestamp).toLocaleString()}
                    </td>

                    <td
                      style={{
                        padding: '8px 12px',
                        fontFamily: 'var(--font-mono)',
                      }}
                    >
                      {item.source_ip}:{item.source_port || ''}
                    </td>

                    <td style={{ padding: '8px 12px' }}>
                      <span
                        style={{
                          padding: '2px 6px',
                          borderRadius: '4px',
                          fontSize: '0.75rem',
                          fontWeight: 600,
                          background:
                            item.http_method === 'GET'
                              ? 'rgba(59, 130, 246, 0.2)'
                              : 'rgba(245, 158, 11, 0.2)',
                          color:
                            item.http_method === 'GET'
                              ? '#60a5fa'
                              : '#fbbf24',
                        }}
                      >
                        {item.http_method}
                      </span>
                    </td>

                    <td
                      style={{
                        padding: '8px 12px',
                        fontFamily: 'var(--font-mono)',
                        color: 'var(--text-primary)',
                      }}
                    >
                      {item.requested_path}
                      {item.query_params && (
                        <span style={{ color: 'var(--text-muted)' }}>
                          ?{item.query_params}
                        </span>
                      )}
                    </td>

                    <td
                      style={{
                        padding: '8px 12px',
                        color: 'var(--text-secondary)',
                        maxWidth: '240px',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {item.user_agent || '-'}
                    </td>

                    <td style={{ padding: '8px 12px' }}>
                      <span
                        style={{
                          color:
                            item.response_status >= 400
                              ? '#fbbf24'
                              : '#34d399',
                          fontWeight: 600,
                        }}
                      >
                        {item.response_status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
