import { Navigate, Outlet, useLocation } from 'react-router';
import { useAuth } from '../hooks/useAuth';
import { paths } from '@/app/paths';
import AuthLoading from './AuthLoading';

// Shows the protected page only when someone is signed in
// which remembers the page they wanted (state.from) and returns there afterwards.
export default function RequireAuth() {
  const { status, user, needsOrganization } = useAuth();
  const location = useLocation();

  if (status === 'loading') {
    return <AuthLoading />;
  }
  if (!user) {
    return <Navigate to={paths.signIn} replace state={{ from: location }} />;
  }
  if (needsOrganization && location.pathname !== paths.selectOrganization) {
    return <Navigate to={paths.selectOrganization} replace state={{ from: location }} />;
  }
  return <Outlet />;
}
