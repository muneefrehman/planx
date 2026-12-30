import { Navigate, Outlet, useLocation } from 'react-router';
import { paths } from '@/app/paths';
import { useAuth } from '../hooks/useAuth';
import AuthLoading from './AuthLoading';

// Shows the app only to signed-in users. Everyone else goes to sign-in,
// which remembers the page they wanted (state.from) and returns there afterwards.
// Users with several organizations pick one first.
export default function RequireAuth() {
  const { status, user, organization, needsOrganization } = useAuth();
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
  // Signed in without any organization: only possible to accept an invitation
  const nothingToOpen = !organization && !needsOrganization && !user.superAdmin;
  if (nothingToOpen && location.pathname !== paths.receivedInvitations) {
    return <Navigate to={paths.receivedInvitations} replace />;
  }
  return <Outlet />;
}
