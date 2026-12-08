import { createBrowserRouter, Outlet } from 'react-router';
import AppLayout from '@/components/layout/AppLayout';
import { AuthProvider } from '@/features/auth';
import { HomePage } from '@/pages/HomePage';
import { NotFoundPage } from '@/pages/NotFoundPage';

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
        // Every page inside the app frame (sidebar + header)
        element: <AppLayout />,
        children: [
          // Temporary: replaced by dashboard later
          { index: true, element: <HomePage /> },
        ],
      },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]);
