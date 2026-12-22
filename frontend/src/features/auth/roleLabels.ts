import type { MembershipRole } from './types';

/** German names of the roles, for the organization picker and the header. */
export const roleLabels: Record<MembershipRole, string> = {
  ADMIN: 'Admin',
  STAFF: 'Mitarbeitende',
  COACH: 'Coach',
};
