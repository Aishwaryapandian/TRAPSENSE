import { apiClient } from './client';

/**
 * Check backend service health status.
 * @returns {Promise<{ status: string, service: string, version: string, environment: string, timestamp: string }>}
 */
export async function getBackendHealth() {
  return apiClient('/api/v1/health');
}
