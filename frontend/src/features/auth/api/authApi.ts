import { apiClient } from '@/lib/api-client';
import { errorStatus } from '@/lib/api-errors';

export type MembershipRole = 'ADMIN' | 'STAFF' | 'COACH';

export interface SessionUser {
  id: string;
  email: string;
  fullName: string;
  superAdmin: boolean;
}

export interface SessionOrganization {
  id: string;
  name: string;
  role: MembershipRole;
}

/** What the backend returns after login, organization selection and /me. */
export interface Session {
  user: SessionUser;
  currentOrganization: SessionOrganization | null;
  organizations: SessionOrganization[];
  organizationSelectionRequired: boolean;
}

/** Makes sure the XSRF-TOKEN cookie exists before the first POST. */
async function ensureCsrfToken(): Promise<void> {
  if (!document.cookie.split('; ').some((cookie) => cookie.startsWith('XSRF-TOKEN='))) {
    await apiClient.get('/auth/csrf');
  }
}

/** The current session, or null if nobody is logged in. */
export async function fetchSession(): Promise<Session | null> {
  try {
    const response = await apiClient.get<Session>('/auth/me');
    return response.data;
  } catch (error) {
    if (errorStatus(error) === 401) return null;
    throw error;
  }
}

export async function login(email: string, password: string): Promise<Session> {
  await ensureCsrfToken();
  const response = await apiClient.post<Session>('/auth/login', { email, password });
  return response.data;
}

export async function selectOrganization(organizationId: string): Promise<Session> {
  await ensureCsrfToken();
  const response = await apiClient.post<Session>('/auth/select-organization', { organizationId });
  return response.data;
}

export async function logout(): Promise<void> {
  await ensureCsrfToken();
  await apiClient.post('/auth/logout');
}

/** Sends the reset link by e-mail. The backend never says whether the account exists. */
export async function requestPasswordReset(email: string): Promise<void> {
  await ensureCsrfToken();
  await apiClient.post('/auth/password-reset/request', { email });
}

/** Whether a reset link can still be used. */
export async function isResetTokenValid(token: string): Promise<boolean> {
  await ensureCsrfToken();
  try {
    await apiClient.post('/auth/password-reset/check', { token });
    return true;
  } catch (error) {
    if (errorStatus(error) === 410) return false;
    throw error;
  }
}

export async function confirmPasswordReset(token: string, password: string): Promise<void> {
  await ensureCsrfToken();
  await apiClient.post('/auth/password-reset/confirm', { token, password });
}
