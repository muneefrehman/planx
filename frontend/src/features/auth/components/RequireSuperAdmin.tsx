import { Navigate, Outlet } from 'react-router';
import { paths } from '@/app/paths';
import { useAuth } from '../hooks/useAuth';

// Shows the page only to the PlanX team. Use it inside RequireAuth.
// This is only for convenience: the backend checks the role on every request.
export default function RequireSuperAdmin() {
  const { user } = useAuth();
  return user?.superAdmin ? <Outlet /> : <Navigate to={paths.home} replace />;
}
