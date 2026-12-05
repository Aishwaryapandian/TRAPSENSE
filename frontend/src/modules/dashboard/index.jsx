
import React, { useEffect, useState } from 'react';
import { getDecoyStatus } from '../../api/decoys';

/**
 * TRAPSENSE Monitoring Dashboard.
 * Displays backend health and live primary decoy status.
 */
export function MonitoringDashboard({ backendInfo }) {
  const [decoyStatus, setDecoyStatus] = useState(null);
  const [decoyError, setDecoyError] = useState(false);

  useEffect(() => {
    let active = true;

    const loadDecoyStatus = async () => {
      try {
        const data = await getDecoyStatus('http-decoy-primary');

        if (active) {
          setDecoyStatus(data);
          setDecoyError(false);
        }
      } catch {
        if (active) {
          setDecoyError(true);
        }
      }
    };

    loadDecoyStatus();

    const interval = setInterval(loadDecoyStatus, 10000);

    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  const decoyRunning = decoyStatus?.is_running === true;

  return (
    <div className="module-container">
      <div className="module-header">
        <h2>System Monitoring Dashboard</h2>
        <p className="module-desc">
          High-level operational overview of TRAPSENSE deception services,
          active engagements, and telemetry.
        </p>
      </div>

      <div className="grid-cards">
        <div className="card">
          <div className="card-title">Backend Architecture</div>
          <div className="card-value">
            {backendInfo ? backendInfo.service : 'Connecting...'}
          </div>
          <div className="card-foot">
            Version {backendInfo ? backendInfo.version : '0.1.0'}
          </div>
        </div>

        <div className="card">
          <div className="card-title">Runtime Environment</div>
          <div className="card-value text-accent">
            {backendInfo ? backendInfo.environment : 'Pending'}
          </div>
          <div className="card-foot">FastAPI Async Core</div>
        </div>

        <div className="card">
          <div className="card-title">Persistence Layer</div>
          <div className="card-value">PostgreSQL</div>
          <div className="card-foot">trapsense_db</div>
        </div>

        <div className="card">
          <div className="card-title">Primary HTTP Decoy Status</div>
          <div className="card-value">
            {decoyError
              ? 'Unavailable'
              : decoyStatus
                ? decoyRunning
                  ? 'Running'
                  : 'Stopped'
                : 'Checking...'}
          </div>
          <div className="card-foot">
            {decoyStatus
              ? `${decoyStatus.host}:${decoyStatus.port} | ${decoyStatus.total_recorded_interactions} interactions`
              : 'http-decoy-primary'}
          </div>
        </div>
      </div>
    </div>
  );
}
