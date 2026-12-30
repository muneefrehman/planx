import { apiClient } from './api-client';

/** Makes sure the XSRF-TOKEN cookie exists. Call this before every POST, PUT and DELETE. */
export async function ensureCsrfToken(): Promise<void> {
  if (!document.cookie.split('; ').some((cookie) => cookie.startsWith('XSRF-TOKEN='))) {
    await apiClient.get('/auth/csrf');
  }
}
