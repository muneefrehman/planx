import type { MembershipRole } from '@/features/auth';
import { apiClient } from '@/lib/api-client';
import { errorStatus } from '@/lib/api-errors';
import { ensureCsrfToken } from '@/lib/csrf';

/** What an invitation link is for. */
export interface InvitationLink {
  email: string;
  organizationNames: string[];
}

/** An invitation for the signed-in user. */
export interface ReceivedInvitation {
  id: string;
  organizationName: string;
  role: MembershipRole;
  expiresAt: string;
}

/** Returns null if the link can't be used any more. */
export async function checkInvitationLink(token: string): Promise<InvitationLink | null> {
  await ensureCsrfToken();
  try {
    const response = await apiClient.post<InvitationLink>('/auth/invitation-link/check', { token });
    return response.data;
  } catch (error) {
    if (errorStatus(error) === 410) return null;
    throw error;
  }
}

/** Creates the account. Afterwards the person signs in with the new password. */
export async function acceptInvitationLink(input: {
  token: string;
  fullName: string;
  password: string;
}): Promise<void> {
  await ensureCsrfToken();
  await apiClient.post('/auth/invitation-link/accept', input);
}

export async function fetchReceivedInvitations(): Promise<ReceivedInvitation[]> {
  const response = await apiClient.get<ReceivedInvitation[]>('/auth/invitations');
  return response.data;
}

export async function acceptReceivedInvitation(id: string): Promise<void> {
  await ensureCsrfToken();
  await apiClient.post(`/auth/invitations/${id}/accept`);
}
