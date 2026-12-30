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

/**
 * Admins work with the invitations of their own organization (no organizationId).
 * The PlanX team gives an organizationId and only works with the invitations of its Admins.
 */
function invitationsUrl(organizationId?: string): string {
  return organizationId ? `/admin/organizations/${organizationId}/invitations` : '/invitations';
}

export async function fetchInvitations(organizationId?: string): Promise<Invitation[]> {
  const response = await apiClient.get<Invitation[]>(invitationsUrl(organizationId));
  return response.data;
}

/** With an organizationId, the role is always Admin. */
export async function sendInvitation(
  input: { email: string; role: MembershipRole },
  organizationId?: string,
): Promise<Invitation> {
  await ensureCsrfToken();
  const body = organizationId ? { email: input.email } : input;
  const response = await apiClient.post<Invitation>(invitationsUrl(organizationId), body);
  return response.data;
}

/** Sends the e-mail again. The invitation is then valid for another 7 days. */
export async function resendInvitation(id: string, organizationId?: string): Promise<Invitation> {
  await ensureCsrfToken();
  const response = await apiClient.post<Invitation>(
    `${invitationsUrl(organizationId)}/${id}/resend`,
  );
  return response.data;
}

export async function withdrawInvitation(id: string, organizationId?: string): Promise<void> {
  await ensureCsrfToken();
  await apiClient.delete(`${invitationsUrl(organizationId)}/${id}`);
}
