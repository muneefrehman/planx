import { createBrowserRouter, Outlet } from 'react-router';
import AppLayout from '@/components/layout/AppLayout';
import {
  AuthProvider,
  RedirectIfSignedIn,
  RequireAdmin,
  RequireAuth,
  RequireSuperAdmin,
} from '@/features/auth';
import { paths } from '@/app/paths';
import { CalendarPage } from '@/pages/CalendarPage';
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
import { SelectOrganizationPage } from '@/pages/SelectOrganizationPage';
import { ResetPasswordPage } from '@/pages/ResetPasswordPage';
import { BenutzerPage } from '@/pages/BenutzerPage';
import { AcceptInvitationPage } from '@/pages/AcceptInvitationPage';
import { ReceivedInvitationsPage } from '@/pages/ReceivedInvitationsPage';
import { OrganisationenPage } from '@/pages/OrganisationenPage';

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
          { path: paths.selectOrganization, element: <SelectOrganizationPage /> },
          { path: paths.receivedInvitations, element: <ReceivedInvitationsPage /> },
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
                  {
                    // Only for Admins of the current organization
                    element: <RequireAdmin />,
                    children: [
                      {
                        path: paths.benutzer,
                        element: <BenutzerPage />,
                        handle: { title: 'Benutzer' },
                      },
                    ],
                  },
                  {
                    // Only for the PlanX team
                    element: <RequireSuperAdmin />,
                    children: [
                      {
                        path: paths.organisationen,
                        element: <OrganisationenPage />,
                        handle: { title: 'Organisationen' },
                      },
                    ],
                  },
                ],
              },
            ],
          },
        ],
      },
      // Works signed in or not, so it's outside both guards
      { path: paths.resetPassword, element: <ResetPasswordPage /> },
      { path: paths.acceptInvitation, element: <AcceptInvitationPage /> },
      { path: '*', element: <NotFoundPage /> },
    ],
  },
]);
