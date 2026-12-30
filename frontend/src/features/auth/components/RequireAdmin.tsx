import { Navigate, Outlet } from 'react-router';
import { paths } from '@/app/paths';
import { useAuth } from '../hooks/useAuth';

// Shows the page only to Admins of the current organization. Use it inside RequireAuth.
// This is only for convenience: the backend checks the role on every request.
export default function RequireAdmin() {
  const { organization } = useAuth();
  return organization?.role === 'ADMIN' ? <Outlet /> : <Navigate to={paths.home} replace />;
}
