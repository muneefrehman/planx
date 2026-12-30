import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as invitationsApi from '../api/invitationsApi';

// organizationId is only for the PlanX team. Admins leave it out: the backend knows their organization.
const invitationsKey = (organizationId?: string) => ['invitations', organizationId ?? 'own'];

/** The open and expired invitations of an organization. */
export function useInvitations(organizationId?: string) {
  return useQuery({
    queryKey: invitationsKey(organizationId),
    queryFn: () => invitationsApi.fetchInvitations(organizationId),
  });
}

export function useSendInvitation(organizationId?: string) {
  return useInvitationMutation(invitationsApi.sendInvitation, organizationId);
}

export function useResendInvitation(organizationId?: string) {
  return useInvitationMutation(invitationsApi.resendInvitation, organizationId);
}

export function useWithdrawInvitation(organizationId?: string) {
  return useInvitationMutation(invitationsApi.withdrawInvitation, organizationId);
}

/** Loads the list again afterwards, also after an error: someone else may have changed it. */
function useInvitationMutation<Input, Result>(
  send: (input: Input, organizationId?: string) => Promise<Result>,
  organizationId?: string,
) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (input: Input) => send(input, organizationId),
    onSettled: () => queryClient.invalidateQueries({ queryKey: invitationsKey(organizationId) }),
  });
}
