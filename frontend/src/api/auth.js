
import { apiClient } from './client';

export async function loginAdmin(username, password) {
  const result = await apiClient('/api/v1/auth/login', {
    method: 'POST',
    body: JSON.stringify({ username, password }),
  });

  sessionStorage.setItem('trapsense_csrf', result.csrf_token);
  return result;
}

export async function checkAdminSession() {
  return apiClient('/api/v1/auth/me');
}

export async function logoutAdmin() {
  try {
    return await apiClient('/api/v1/auth/logout', {
      method: 'POST',
    });
  } finally {
    sessionStorage.removeItem('trapsense_csrf');
  }
}
