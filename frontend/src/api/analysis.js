
import { apiClient } from './client';

/**
 * Trigger behavior analysis for all captured decoy interactions.
 */
export async function runAnalysis() {
  return apiClient('/api/v1/analysis/run', {
    method: 'POST',
  });
}

/**
 * Fetch attacker behavior profiles.
 */
export async function getAnalysisProfiles(params = {}) {
  const queryParams = new URLSearchParams();

  if (params.sourceIp) {
    queryParams.set('source_ip', params.sourceIp);
  }

  if (params.decoyId) {
    queryParams.set('decoy_id', params.decoyId);
  }

  if (params.category) {
    queryParams.set('category', params.category);
  }

  if (params.limit) {
    queryParams.set('limit', params.limit);
  }

  if (params.offset) {
    queryParams.set('offset', params.offset);
  }

  const queryStr = queryParams.toString()
    ? `?${queryParams.toString()}`
    : '';

  return apiClient(`/api/v1/analysis/profiles${queryStr}`);
}

/**
 * Fetch one attacker profile by source IP and optional decoy ID.
 */
export async function getAnalysisProfile(sourceIp, decoyId) {
  const queryParams = new URLSearchParams();

  if (decoyId) {
    queryParams.set('decoy_id', decoyId);
  }

  const queryStr = queryParams.toString()
    ? `?${queryParams.toString()}`
    : '';

  return apiClient(
    `/api/v1/analysis/profiles/${encodeURIComponent(sourceIp)}${queryStr}`
  );
}
