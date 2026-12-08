import { useState } from 'react';
import type { ReactNode } from 'react';
import type { User } from '../types';
import { AuthContext } from './authContext';

const STORAGE_KEY = 'planx-user';

// Restore the signed-in user after a reload (only while the app is open)
function loadUser(): User | null {
  try {
    const saved = sessionStorage.getItem(STORAGE_KEY);
    return saved ? (JSON.parse(saved) as User) : null;
  } catch {
    return null;
  }
}

// SIMULATED server request. Replace this function with the real backend call later.
async function fakeSignInRequest(email: string, password: string): Promise<User> {
  await new Promise((resolve) => setTimeout(resolve, 800)); // network delay
  if (password === 'falsch') {
    throw new Error('E-Mail oder Passwort ist falsch.');
  }
  return { email, name: email.split('@')[0] };
}

// SIMULATED password-reset request. Replace with the real backend call later.
async function fakePasswordResetRequest(_email: string): Promise<void> {
  await new Promise((resolve) => setTimeout(resolve, 800));
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(loadUser);

  const signIn = async (email: string, password: string) => {
    const signedInUser = await fakeSignInRequest(email, password);
    setUser(signedInUser);
    try {
      sessionStorage.setItem(STORAGE_KEY, JSON.stringify(signedInUser));
    } catch {
      // Storage not available: the user stays signed in until the next reload
    }
  };

  const signOut = () => {
    setUser(null);
    try {
      sessionStorage.removeItem(STORAGE_KEY);
    } catch {
      // Nothing to clean up
    }
  };

  const requestPasswordReset = async (email: string) => {
    await fakePasswordResetRequest(email);
  };

  return (
    <AuthContext.Provider value={{ user, signIn, signOut, requestPasswordReset }}>
      {children}
    </AuthContext.Provider>
  );
}
