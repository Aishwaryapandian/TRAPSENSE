
import { apiClient } from './client';

const DEFAULT_DECOY_HOST =
  import.meta.env.VITE_DECOY_HOST || '127.0.0.1';

export async function getDecoyStatus(decoyId) {
  const query = decoyId ? `?decoy_id=${encodeURIComponent(decoyId)}` : '';
  return apiClient(`/api/v1/decoys/status${query}`);
}

export async function getPublicDecoyStatus() {
  return apiClient('/api/v1/decoys/public-status');
}

export async function getDecoyInteractions(params = {}) {
  const queryParams = new URLSearchParams();

  if (params.decoyId) queryParams.set('decoy_id', params.decoyId);
  if (params.httpMethod) queryParams.set('http_method', params.httpMethod);
  if (params.sourceIp) queryParams.set('source_ip', params.sourceIp);
  if (params.limit) queryParams.set('limit', params.limit);
  if (params.offset) queryParams.set('offset', params.offset);

  const queryStr = queryParams.toString()
    ? `?${queryParams.toString()}`
    : '';

  return apiClient(`/api/v1/decoys/interactions${queryStr}`);
}

export async function startDecoy(config = {}) {
  return apiClient('/api/v1/decoys/start', {
    method: 'POST',
    body: JSON.stringify({
      host: config.host || DEFAULT_DECOY_HOST,
      port: config.port || 8080,
      decoy_id: config.decoyId || 'http-decoy-primary',
    }),
  });
}

export async function stopDecoy(decoyId) {
  const query = decoyId ? `?decoy_id=${encodeURIComponent(decoyId)}` : '';
  return apiClient(`/api/v1/decoys/stop${query}`, {
    method: 'POST',
  });
}
