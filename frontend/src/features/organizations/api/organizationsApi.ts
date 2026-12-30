import { apiClient } from '@/lib/api-client';
import { ensureCsrfToken } from '@/lib/csrf';

export interface Plan {
  code: string;
  name: string;
  /** null means unlimited */
  maxUsers: number | null;
}

/** An organization as the PlanX team sees it. */
export interface ManagedOrganization {
  id: string;
  name: string;
  active: boolean;
  /** null if it has no plan yet */
  plan: Plan | null;
  userCount: number;
  /** ISO date */
  createdAt: string;
}

export interface OrganizationInput {
  name: string;
  planCode: string;
}

export async function fetchPlans(): Promise<Plan[]> {
  const response = await apiClient.get<Plan[]>('/admin/plans');
  return response.data;
}

export async function fetchOrganizations(): Promise<ManagedOrganization[]> {
  const response = await apiClient.get<ManagedOrganization[]>('/admin/organizations');
  return response.data;
}

export async function createOrganization(input: OrganizationInput): Promise<ManagedOrganization> {
  await ensureCsrfToken();
  const response = await apiClient.post<ManagedOrganization>('/admin/organizations', input);
  return response.data;
}

export async function updateOrganization(
  id: string,
  input: OrganizationInput,
): Promise<ManagedOrganization> {
  await ensureCsrfToken();
  const response = await apiClient.put<ManagedOrganization>(`/admin/organizations/${id}`, input);
  return response.data;
}

export async function setOrganizationActive(
  id: string,
  active: boolean,
): Promise<ManagedOrganization> {
  await ensureCsrfToken();
  const action = active ? 'activate' : 'deactivate';
  const response = await apiClient.post<ManagedOrganization>(
    `/admin/organizations/${id}/${action}`,
  );
  return response.data;
}
