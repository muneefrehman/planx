import { Navigate, Outlet, useLocation } from 'react-router';
import { useAuth } from '../hooks/useAuth';
import AuthLoading from './AuthLoading';

interface RedirectState {
  from?: { pathname: string };
}

// Shows guest-only pages (like sign-in) only when nobody is signed in.
// Signed-in users are sent to the page they wanted before sign-in (default: home).
export default function RedirectIfSignedIn() {
  const { status, user } = useAuth();
  const location = useLocation();
  const from = (location.state as RedirectState | null)?.from?.pathname ?? '/';

  if (status === 'loading') {
    return <AuthLoading />;
  }
  if (user) {
    return <Navigate to={from} replace />;
  }
  return <Outlet />;
}
