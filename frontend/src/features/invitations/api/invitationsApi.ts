import type { MembershipRole } from '@/features/auth';
import { apiClient } from '@/lib/api-client';
import { ensureCsrfToken } from '@/lib/csrf';

/** An invitation that hasn't been accepted yet. */
export interface Invitation {
  id: string;
  email: string;
  role: MembershipRole;
  /** ISO date, e.g. "2027-01-05T10:15:30Z" */
  expiresAt: string;
  expired: boolean;
}

export async function fetchInvitations(): Promise<Invitation[]> {
  const response = await apiClient.get<Invitation[]>('/invitations');
  return response.data;
}

export async function sendInvitation(input: {
  email: string;
  role: MembershipRole;
}): Promise<Invitation> {
  await ensureCsrfToken();
  const response = await apiClient.post<Invitation>('/invitations', input);
  return response.data;
}

/** Sends the e-mail again. The invitation is then valid for another 7 days. */
export async function resendInvitation(id: string): Promise<Invitation> {
  await ensureCsrfToken();
  const response = await apiClient.post<Invitation>(`/invitations/${id}/resend`);
  return response.data;
}

export async function withdrawInvitation(id: string): Promise<void> {
  await ensureCsrfToken();
  await apiClient.delete(`/invitations/${id}`);
}
