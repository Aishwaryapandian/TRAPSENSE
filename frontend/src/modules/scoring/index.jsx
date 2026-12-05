
import React, { useEffect, useState } from 'react';
import { apiClient } from '../../api/client';

export function ScoringModule() {
  const [profiles, setProfiles] = useState([]);
  const [selectedIp, setSelectedIp] = useState('');
  const [result, setResult] = useState(null);
  const [profilesLoading, setProfilesLoading] = useState(true);
  const [scoreLoading, setScoreLoading] = useState(false);
  const [error, setError] = useState('');

  async function loadProfiles() {
    setProfilesLoading(true);
    setError('');

    try {
      const data = await apiClient('/api/v1/analysis/profiles?limit=500');
      const items = data.items || [];

      setProfiles(items);

      if (items.length === 0) {
        setSelectedIp('');
        setResult(null);
      } else {
        setSelectedIp((currentIp) =>
          items.some((profile) => profile.source_ip === currentIp)
            ? currentIp
            : items[0].source_ip
        );
      }
    } catch (err) {
      setError(err.message || 'Unable to load attacker profiles.');
      setProfiles([]);
      setResult(null);
    } finally {
      setProfilesLoading(false);
    }
  }

  async function loadScore(sourceIp) {
    if (!sourceIp) {
      setResult(null);
      return;
    }

    setScoreLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await apiClient(
        `/api/v1/scoring/profiles/${encodeURIComponent(sourceIp)}`
      );
      setResult(data);
    } catch (err) {
      setError(err.message || 'Could not load engagement score.');
    } finally {
      setScoreLoading(false);
    }
  }

  useEffect(() => {
    loadProfiles();
  }, []);

  useEffect(() => {
    if (!profilesLoading && selectedIp) {
      loadScore(selectedIp);
    }
  }, [selectedIp, profilesLoading]);

  const formatLabel = (name) =>
    name.replace(/_/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase());

  return (
    <div className="module-container">
      <div className="module-header">
        <h2>Decoy Engagement Scoring</h2>
        <p className="module-desc">
          Evidence-based scoring of observed attacker engagement with the
          TRAPSENSE decoy environment.
        </p>

        <button
          onClick={loadProfiles}
          disabled={profilesLoading || scoreLoading}
        >
          {profilesLoading ? 'Refreshing...' : 'Refresh Profiles'}
        </button>
      </div>

      <div className="empty-state-card">
        <h3>Select Attacker Profile</h3>

        {profilesLoading && <p>Loading attacker profiles...</p>}

        {!profilesLoading && profiles.length === 0 && (
          <p>
            No attacker profiles found. Capture decoy interactions and run
            Behavior Analysis first.
          </p>
        )}

        {!profilesLoading && profiles.length > 0 && (
          <>
            <label htmlFor="scoring-source-ip">Attacker Source IP</label>
            <select
              id="scoring-source-ip"
              value={selectedIp}
              onChange={(event) => setSelectedIp(event.target.value)}
            >
              {profiles.map((profile) => (
                <option key={profile.source_ip} value={profile.source_ip}>
                  {profile.source_ip} — {profile.total_requests} requests
                </option>
              ))}
            </select>
          </>
        )}
      </div>

      {error && (
        <div className="empty-state-card" role="alert">
          <h3>Unable to load scoring data</h3>
          <p>{error}</p>
        </div>
      )}

      {scoreLoading && <p>Calculating engagement score...</p>}

      {!scoreLoading && result && (
        <div className="empty-state-card">
          <h3>Decoy Engagement Score</h3>
          <h1>{Number(result.score).toFixed(1)} / 100</h1>
          <h3>{result.interpretation}</h3>
          <p>{result.metric_note}</p>

          <h3>Score Breakdown</h3>
          <ul>
            {Object.entries(result.components || {}).map(([name, value]) => (
              <li key={name}>
                <strong>{formatLabel(name)}:</strong>{' '}
                {Number(value).toFixed(1)}
              </li>
            ))}
          </ul>

          <p>
            <strong>Source IP:</strong> {result.source_ip}
          </p>
        </div>
      )}
    </div>
  );
}
