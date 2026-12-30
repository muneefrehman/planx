import { useEffect, useMemo } from 'react';
import type { ReactNode } from 'react';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { apiClient } from '@/lib/api-client';
import { errorMessage, errorStatus } from '@/lib/api-errors';
import * as authApi from '../api/authApi';
import type { Session } from '../api/authApi';
import type { AuthContextValue } from '../types';
import { AuthContext } from './authContext';

/** Cache key of the session. Everything else in the cache belongs to the current user and organization. */
const SESSION_KEY = ['auth', 'session'] as const;

export function AuthProvider({ children }: { children: ReactNode }) {
  const queryClient = useQueryClient();

  // Ask the backend once when the app starts: is there a valid session cookie?
  const sessionQuery = useQuery({
    queryKey: SESSION_KEY,
    queryFn: authApi.fetchSession,
    staleTime: Infinity, // changes only through login, logout or organization switch
    retry: false,
  });
  const session = sessionQuery.data ?? null;

  // Session expired or ended elsewhere: any 401 from the backend logs the user out in the app too.
  useEffect(() => {
    const id = apiClient.interceptors.response.use(undefined, (error: unknown) => {
      if (errorStatus(error) === 401 && queryClient.getQueryData(SESSION_KEY)) {
        queryClient.removeQueries({ predicate: (query) => query.queryKey[0] !== SESSION_KEY[0] });
        queryClient.setQueryData(SESSION_KEY, null);
      }
      return Promise.reject(error);
    });
    return () => apiClient.interceptors.response.eject(id);
  }, [queryClient]);

  const value = useMemo<AuthContextValue>(() => {
    /** Stores the new session and throws away data that belonged to the previous user or organization. */
    const replaceSession = (next: Session | null) => {
      queryClient.removeQueries({ predicate: (query) => query.queryKey[0] !== SESSION_KEY[0] });
      queryClient.setQueryData(SESSION_KEY, next);
    };

    const signIn = async (email: string, password: string) => {
      try {
        replaceSession(await authApi.login(email, password));
      } catch (error) {
        // SignIn shows error.message, so pass on the backend's German text
        throw new Error(
          errorMessage(error, 'Die Anmeldung ist fehlgeschlagen. Bitte versuchen Sie es erneut.'),
          { cause: error },
        );
      }
    };

    const signOut = async () => {
      try {
        await authApi.logout();
      } finally {
        replaceSession(null); // logged out in the app even if the server couldn't be reached
      }
    };

    const selectOrganization = async (organizationId: string) => {
      try {
        replaceSession(await authApi.selectOrganization(organizationId));
      } catch (error) {
        throw new Error(errorMessage(error, 'Die Organisation konnte nicht gewählt werden.'), {
          cause: error,
        });
      }
    };

    const refreshSession = async () => {
      const next = await authApi.fetchSession();
      // The first organization of someone who had none: no need to ask which one
      const onlyOne = next && !next.currentOrganization && next.organizations.length === 1;
      replaceSession(onlyOne ? await authApi.selectOrganization(next.organizations[0].id) : next);
    };

    const requestPasswordReset = async (email: string) => {
      try {
        await authApi.requestPasswordReset(email);
      } catch (error) {
        throw new Error(errorMessage(error, 'Die E-Mail konnte nicht angefordert werden.'), {
          cause: error,
        });
      }
    };

    const resetPassword = async (token: string, password: string) => {
      await authApi.confirmPasswordReset(token, password);
      replaceSession(null); // the backend has ended all sessions of this user
    };

    return {
      status: sessionQuery.isPending ? 'loading' : 'ready',
      user: session && {
        id: session.user.id,
        email: session.user.email,
        name: session.user.fullName,
        superAdmin: session.user.superAdmin,
      },
      organization: session?.currentOrganization ?? null,
      organizations: session?.organizations ?? [],
      needsOrganization:
        session !== null && !session.currentOrganization && session.organizations.length > 0,
      signIn,
      signOut,
      selectOrganization,
      refreshSession,
      requestPasswordReset,
      resetPassword,
    };
  }, [session, sessionQuery.isPending, queryClient]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
