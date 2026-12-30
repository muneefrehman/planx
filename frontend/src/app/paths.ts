// All URLs of the app in one place. The router and the menu both use these.
export const paths = {
  signIn: '/sign-in',
  home: '/',
  calendar: '/calendar',
  massnahmen: '/massnahmen',
  teilnehmer: '/teilnehmer',
  dokumente: '/dokumente',
  pruefung: '/pruefung',
  upload: '/upload',
  settings: '/settings',
  info: '/info',
  profile: '/profile',
  selectOrganization: '/organisation-waehlen',
  resetPassword: '/passwort-zuruecksetzen',
  benutzer: '/benutzer',
  acceptInvitation: '/einladung-annehmen',
  receivedInvitations: '/einladungen',
} as const;
