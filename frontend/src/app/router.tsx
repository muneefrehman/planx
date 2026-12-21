import { createBrowserRouter, Outlet } from 'react-router';
import AppLayout from '@/components/layout/AppLayout';
import { AuthProvider, RedirectIfSignedIn, RequireAuth } from '@/features/auth';
import { paths } from '@/app/paths';
import { CalendarPage } from '@/pages/CalendarPage';
import { TerminGeneratorPage } from '@/pages/TerminGeneratorPage';
import { DashboardPage } from '@/pages/DashboardPage';
import { DokumentePage } from '@/pages/DokumentePage';
import { ErrorPage } from '@/pages/ErrorPage';
import { MassnahmenPage } from '@/pages/MassnahmenPage';
import { NotFoundPage } from '@/pages/NotFoundPage';
import { PruefungPage } from '@/pages/PruefungPage';
import { SettingsPage } from '@/pages/SettingsPage';
import { SignInPage } from '@/pages/SignInPage';
import { TeilnehmerPage } from '@/pages/TeilnehmerPage';
import { UploadPage } from '@/pages/UploadPage';
import { InfoPage } from '@/pages/InfoPage';
import { ProfilePage } from '@/pages/ProfilePage';

export const router = createBrowserRouter([
  {
    // Root: makes the auth state available to every page
    element: (
      <AuthProvider>
        <Outlet />
      </AuthProvider>
    ),
    // Last line of defence: if anything outside a page crashes
    errorElement: <ErrorPage />,
    children: [
      {
        // Guest only pages: signed-in users are sent back to the app
        element: <RedirectIfSignedIn />,
        children: [{ path: paths.signIn, element: <SignInPage /> }],
      },
      {
        // Everything below needs a signed-in user
        element: <RequireAuth />,
        children: [
          {
            // Every page inside the app frame (sidebar + header)
            element: <AppLayout />,
            children: [
              {
                // If a page crashes, the error shows here and the menu stays usable
                errorElement: <ErrorPage />,
                children: [
                  { path: paths.home, element: <DashboardPage />, handle: { title: 'Dashboard' } },
                  {
                    path: paths.calendar,
                    element: <CalendarPage />,
                    handle: { title: 'Kalender' },
                  },
                  {
                    path: paths.terminGenerator,
                    element: <TerminGeneratorPage />,
                    handle: { title: 'Termin generieren' },
                  },
                  {
                    path: paths.dokumente,
                    element: <DokumentePage />,
                    handle: { title: 'Dokumente' },
                  },
                  {
                    path: paths.massnahmen,
                    element: <MassnahmenPage />,
                    handle: { title: 'Massnahmen' },
                  },
                  { path: paths.pruefung, element: <PruefungPage />, handle: { title: 'Prüfung' } },
                  {
                    path: paths.settings,
                    element: <SettingsPage />,
                    handle: { title: 'Einstellungen' },
                  },
                  {
                    path: paths.teilnehmer,
                    element: <TeilnehmerPage />,
                    handle: { title: 'Teilnehmer' },
                  },
                  { path: paths.upload, element: <UploadPage />, handle: { title: 'Upload' } },
                  { path: paths.info, element: <InfoPage />, handle: { title: 'Info' } },
                  { path: paths.profile, element: <ProfilePage />, handle: { title: 'Profil' } },
                ],
              },
            ],
          },
        ],
      },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]);
