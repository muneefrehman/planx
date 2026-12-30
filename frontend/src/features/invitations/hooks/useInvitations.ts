import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as invitationsApi from '../api/invitationsApi';

const INVITATIONS_KEY = ['invitations'] as const;

/** The open and expired invitations of the current organization. */
export function useInvitations() {
  return useQuery({ queryKey: INVITATIONS_KEY, queryFn: invitationsApi.fetchInvitations });
}

export function useSendInvitation() {
  return useInvitationMutation(invitationsApi.sendInvitation);
}

export function useResendInvitation() {
  return useInvitationMutation(invitationsApi.resendInvitation);
}

export function useWithdrawInvitation() {
  return useInvitationMutation(invitationsApi.withdrawInvitation);
}

/** Loads the list again afterwards, also after an error: someone else may have changed it. */
function useInvitationMutation<Input, Result>(mutationFn: (input: Input) => Promise<Result>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn,
    onSettled: () => queryClient.invalidateQueries({ queryKey: INVITATIONS_KEY }),
  });
}
