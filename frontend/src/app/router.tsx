import { createBrowserRouter, Outlet } from 'react-router';
import AppLayout from '@/components/layout/AppLayout';
import { AuthProvider, RedirectIfSignedIn, RequireAuth } from '@/features/auth';
import { DashboardPage } from '@/pages/DashboardPage';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { SignInPage } from '@/pages/SignInPage';

export const router = createBrowserRouter([
  {
    // Root: makes the auth state available to every page
    element: (
      <AuthProvider>
        <Outlet />
      </AuthProvider>
    ),
    children: [
      {
        // Guest only pages: signed-in users are sent back to the app
        element: <RedirectIfSignedIn />,
        children: [{ path: 'sign-in', element: <SignInPage /> }],
      },
      {
        // Everything below needs a signed-in user
        element: <RequireAuth />,
        children: [
          {
            // Every page inside the app frame (sidebar + header)
            element: <AppLayout />,
            children: [{ index: true, element: <DashboardPage /> }],
          },
        ],
      },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]);
