import type { SessionOrganization } from './api/authApi';

export type { MembershipRole, SessionOrganization as Organization } from './api/authApi';

export interface User {
  id: string;
  email: string;
  name: string;
  superAdmin: boolean;
}

export interface AuthContextValue {
  /** 'loading' only while the app asks the backend who is logged in, right after it starts. */
  status: 'loading' | 'ready';
  user: User | null;
  /** The organization this session works in, or null until one is selected. */
  organization: SessionOrganization | null;
  /** All organizations the user may switch to. */
  organizations: SessionOrganization[];
  /** True if the user must pick an organization before using the app. */
  needsOrganization: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
  /** Loads the session again, e.g. after accepting an invitation to another organization. */
  refreshSession: () => Promise<void>;
  selectOrganization: (organizationId: string) => Promise<void>;
  /** Asks the backend to send a reset link by e-mail. */
  requestPasswordReset: (email: string) => Promise<void>;
  /** Sets a new password with the token from the e-mail. Ends all sessions, also the one in this browser. */
  resetPassword: (token: string, password: string) => Promise<void>;
}
