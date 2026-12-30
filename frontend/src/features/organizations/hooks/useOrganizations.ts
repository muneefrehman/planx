import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import * as organizationsApi from '../api/organizationsApi';
import type { OrganizationInput } from '../api/organizationsApi';

const ORGANIZATIONS_KEY = ['admin', 'organizations'] as const;

export function useOrganizations() {
  return useQuery({ queryKey: ORGANIZATIONS_KEY, queryFn: organizationsApi.fetchOrganizations });
}

export function usePlans() {
  return useQuery({ queryKey: ['admin', 'plans'], queryFn: organizationsApi.fetchPlans });
}

/** Creates an organization, or changes the one with this id. */
export function useSaveOrganization(id?: string) {
  return useOrganizationMutation((input: OrganizationInput) =>
    id
      ? organizationsApi.updateOrganization(id, input)
      : organizationsApi.createOrganization(input),
  );
}

export function useSetOrganizationActive() {
  return useOrganizationMutation(({ id, active }: { id: string; active: boolean }) =>
    organizationsApi.setOrganizationActive(id, active),
  );
}

/** Loads the list again afterwards, also after an error: someone else may have changed it. */
function useOrganizationMutation<Input, Result>(mutationFn: (input: Input) => Promise<Result>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn,
    onSettled: () => queryClient.invalidateQueries({ queryKey: ORGANIZATIONS_KEY }),
  });
}
