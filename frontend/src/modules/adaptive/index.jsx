
import React, { useState } from 'react';
import { apiClient } from '../../api/client';

const CATEGORIES = [
  'Reconnaissance',
  'Credential Discovery',
  'Sensitive File Discovery',
  'Web Enumeration',
  'Repeated Probing',
];

export function AdaptiveModule() {
  const [category, setCategory] = useState('Sensitive File Discovery');
  const [score, setScore] = useState(50);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function previewResponse() {
    setLoading(true);
    setError('');
    setResult(null);

    try {
      const data = await apiClient('/api/v1/adaptive/preview', {
        method: 'POST',
        body: JSON.stringify({
          categories: [category],
          engagement_score: Number(score),
        }),
      });
      setResult(data);
    } catch (err) {
      setError(err.message || 'Unable to preview adaptive response.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="module-container">
      <div className="module-header">
        <h2>Adaptive Deception Engine</h2>
        <p className="module-desc">
          Preview predefined decoy responses based on observed behavior
          categories and engagement scores.
        </p>
      </div>

      <div className="empty-state-card">
        <h3>Adaptive Response Preview</h3>
        <p>Select a behavior category and engagement score.</p>

        <label htmlFor="adaptive-category">Behavior Category</label>
        <select
          id="adaptive-category"
          value={category}
          onChange={(e) => setCategory(e.target.value)}
        >
          {CATEGORIES.map((item) => (
            <option key={item} value={item}>{item}</option>
          ))}
        </select>

        <br /><br />

        <label htmlFor="adaptive-score">
          Engagement Score: {score}/100
        </label>
        <input
          id="adaptive-score"
          type="range"
          min="0"
          max="100"
          value={score}
          onChange={(e) => setScore(Number(e.target.value))}
        />

        <br /><br />

        <button onClick={previewResponse} disabled={loading}>
          {loading ? 'Previewing...' : 'Preview Adaptive Response'}
        </button>

        {error && (
          <p role="alert">Error: {error}</p>
        )}

        {result && (
          <div>
            <hr />
            <h3>Preview Result</h3>
            <p><strong>Profile:</strong> {result.response_profile}</p>
            <p><strong>Reason:</strong> {result.reason}</p>
            <p><strong>Mode:</strong> {result.mode}</p>
            <p><strong>Response Body:</strong></p>
            <pre>{JSON.stringify(result.response_body, null, 2)}</pre>
          </div>
        )}
      </div>
    </div>
  );
}
