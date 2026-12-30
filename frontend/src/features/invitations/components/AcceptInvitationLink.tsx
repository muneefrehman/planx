import { useState } from 'react';
import { useNavigate } from 'react-router';
import { useQuery } from '@tanstack/react-query';
import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import { paths } from '@/app/paths';
import CenteredCard from '@/components/CenteredCard';
import LoadingIndicator from '@/components/LoadingIndicator';
import RetryAlert from '@/components/RetryAlert';
import { NewPasswordForm, useAuth } from '@/features/auth';
import { errorMessage } from '@/lib/api-errors';
import { useLinkToken } from '@/lib/useLinkToken';
import { acceptInvitationLink, checkInvitationLink } from '../api/receivedInvitationsApi';

const listFormat = new Intl.ListFormat('de-DE'); // "A, B und C"

/** For new people, opened from the invitation e-mail: choose a name and password. */
export default function AcceptInvitationLink() {
  const token = useLinkToken();
  // key: a newer link in the same tab starts from the beginning
  return token === null ? <InvalidLink /> : <AcceptWithToken key={token} token={token} />;
}

function AcceptWithToken({ token }: { token: string }) {
  const [outcome, setOutcome] = useState<'open' | 'accepted' | 'expired'>('open');

  const check = useQuery({
    queryKey: ['auth', 'invitation-token', token],
    queryFn: () => checkInvitationLink(token),
    staleTime: Infinity,
    gcTime: 0, // don't keep the token in memory after leaving the page
    retry: false,
  });

  if (outcome === 'accepted') {
    return (
      <CenteredCard title="Willkommen bei PlanX">
        <Alert severity="success">
          Ihr Konto ist eingerichtet. Melden Sie sich jetzt mit Ihrer E-Mail-Adresse und Ihrem neuen
          Passwort an.
        </Alert>
        <SignInButton />
      </CenteredCard>
    );
  }

  if (outcome === 'expired' || check.data === null) {
    return <InvalidLink />;
  }

  return (
    <CenteredCard title="Einladung annehmen">
      {check.isPending && <LoadingIndicator label="Einladung wird geprüft" />}
      {check.isError && (
        <RetryAlert
          message={errorMessage(check.error, 'Die Einladung konnte nicht geprüft werden.')}
          onRetry={() => void check.refetch()}
          retrying={check.isFetching}
        />
      )}
      {check.data && (
        <>
          <Typography sx={{ mb: 3, color: 'planx.textSecondary', overflowWrap: 'anywhere' }}>
            Sie wurden eingeladen von{' '}
            <strong>{listFormat.format(check.data.organizationNames)}</strong>. Ihre E-Mail-Adresse
            für die Anmeldung ist <strong>{check.data.email}</strong>.
          </Typography>
          <NewPasswordForm
            askForName
            submitLabel="Einladung annehmen"
            onSubmit={async ({ fullName, password }) => {
              await acceptInvitationLink({ token, fullName, password });
              setOutcome('accepted');
            }}
            onExpired={() => setOutcome('expired')}
          />
        </>
      )}
    </CenteredCard>
  );
}

function InvalidLink() {
  return (
    <CenteredCard title="Einladung ungültig">
      <Typography sx={{ color: 'planx.textSecondary' }}>
        Dieser Link ist unvollständig, abgelaufen oder wurde bereits verwendet. Wenn Sie Ihr Konto
        schon eingerichtet haben, melden Sie sich einfach an. Sonst bitten Sie Ihre Organisation,
        die Einladung erneut zu senden.
      </Typography>
      <SignInButton />
    </CenteredCard>
  );
}

function SignInButton() {
  const { user, signOut } = useAuth();
  const navigate = useNavigate();

  const goToSignIn = async () => {
    // Someone else may be signed in in this browser. Then the sign-in page would send us to their dashboard.
    if (user) {
      await signOut().catch(() => undefined); // signed out in the app even if the server can't be reached
    }
    navigate(paths.signIn);
  };

  return (
    <Button onClick={() => void goToSignIn()} variant="contained" fullWidth sx={{ mt: 3 }}>
      Zur Anmeldung
    </Button>
  );
}
