
import React, { useEffect, useState } from 'react';
import { apiClient } from '../../api/client';

export function LogsModule() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    apiClient('/api/v1/decoys/interactions?limit=50&offset=0')
      .then((data) => setLogs(data.items || []))
      .catch((err) => setError(err.message || 'Unable to load logs'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="module-container">
      <div className="module-header">
        <h2>Activity Logging & Telemetry</h2>
        <p className="module-desc">
          Recorded interactions from the TRAPSENSE decoy.
        </p>
      </div>

      <div className="empty-state-card">
        <h3>Interaction Logs</h3>

        {loading && <p>Loading logs...</p>}
        {error && <p>Error: {error}</p>}

        {!loading && !error && logs.length === 0 && (
          <p>No interaction logs found.</p>
        )}

        {!loading && !error && logs.length > 0 && (
          <>
            <p>Total logs displayed: {logs.length}</p>
            <div style={{ overflowX: 'auto' }}>
              <table>
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Source IP</th>
                    <th>Method</th>
                    <th>Requested Path</th>
                    <th>Status</th>
                    <th>Timestamp</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map((log) => (
                    <tr key={log.id}>
                      <td>{log.id}</td>
                      <td>{log.source_ip}</td>
                      <td>{log.http_method}</td>
                      <td>{log.requested_path}</td>
                      <td>{log.response_status}</td>
                      <td>{log.timestamp
                        ? new Date(log.timestamp).toLocaleString()
                        : '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
