import { apiClient } from './client';

/**
 * Trigger a full behavior analysis run on all captured decoy interactions.
 * POST /api/v1/analysis/run
 */
export async function runAnalysis() {
  return apiClient('/api/v1/analysis/run', { method: 'POST' });
}

/**
 * Fetch paginated list of attacker behavior profiles.
 * GET /api/v1/analysis/profiles
 */
export async function getAnalysisProfiles(params = {}) {
  const queryParams = new URLSearchParams();
  if (params.sourceIp) queryParams.set('source_ip', params.sourceIp);
  if (params.category) queryParams.set('category', params.category);
  if (params.limit) queryParams.set('limit', params.limit);
  if (params.offset) queryParams.set('offset', params.offset);

  const queryStr = queryParams.toString() ? `?${queryParams.toString()}` : '';
  return apiClient(`/api/v1/analysis/profiles${queryStr}`);
}

/**
 * Fetch a single attacker behavior profile by source IP.
 * GET /api/v1/analysis/profiles/{source_ip}
 */
export async function getAnalysisProfile(sourceIp) {
  return apiClient(`/api/v1/analysis/profiles/${encodeURIComponent(sourceIp)}`);
}
