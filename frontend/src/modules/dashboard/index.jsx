
import React, { useEffect, useState } from 'react';
import {
  getPublicDecoyStatus,
  getDecoyInteractions,
} from '../../api/decoys';

export function MonitoringDashboard({ backendInfo }) {
  const [decoyStatus, setDecoyStatus] = useState(null);
  const [decoyError, setDecoyError] = useState(false);

  const [interactionCount, setInteractionCount] = useState(null);
  const [interactionError, setInteractionError] = useState(false);

  useEffect(() => {
    let active = true;

    const loadDashboardData = async () => {
      try {
        const data = await getPublicDecoyStatus();

        if (active) {
          setDecoyStatus(data);
          setDecoyError(false);
        }
      } catch {
        if (active) {
          setDecoyError(true);
        }
      }

      try {
        // Get total interactions across all decoy services.
        const data = await getDecoyInteractions({ limit: 1 });

        if (active) {
          setInteractionCount(data.total);
          setInteractionError(false);
        }
      } catch {
        if (active) {
          setInteractionError(true);
        }
      }
    };

    loadDashboardData();

    const interval = setInterval(loadDashboardData, 10000);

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
          <div className="card-title">Public HTTP Decoy Status</div>

          <div className="card-value">
            {decoyError
              ? 'Unavailable'
              : decoyStatus
                ? decoyRunning
                  ? 'Running'
                  : 'Unavailable'
                : 'Checking...'}
          </div>

          <div className="card-foot">
            {decoyStatus
              ? `${decoyStatus.public_url} | Public endpoint`
              : 'http-decoy-public'}
          </div>

          <div className="card-foot">
            Public Decoy Interactions:{' '}
            {decoyStatus
              ? decoyStatus.total_recorded_interactions
              : 'Loading...'}
          </div>

          <div className="card-foot">
            Total Recorded Interactions (All Decoys):{' '}
            {interactionError
              ? 'Unavailable'
              : interactionCount !== null
                ? interactionCount
                : 'Loading...'}
          </div>

          <div className="card-foot">
            Auto-refresh every 10 seconds
          </div>
        </div>
      </div>
    </div>
  );
}
