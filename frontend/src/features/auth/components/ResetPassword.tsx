import { useState } from 'react';
import { Link } from 'react-router';
import { useQuery } from '@tanstack/react-query';
import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import Typography from '@mui/material/Typography';
import { paths } from '@/app/paths';
import CenteredCard from '@/components/CenteredCard';
import LoadingIndicator from '@/components/LoadingIndicator';
import RetryAlert from '@/components/RetryAlert';
import { errorMessage } from '@/lib/api-errors';
import { useLinkToken } from '@/lib/useLinkToken';
import { isResetTokenValid } from '../api/authApi';
import { useAuth } from '../hooks/useAuth';
import NewPasswordForm from './NewPasswordForm';

/** Opened from the link in the password reset e-mail. */
export default function ResetPassword() {
  const token = useLinkToken();
  // key: a newer link in the same tab starts from the beginning
  return token === null ? <InvalidLink /> : <ResetWithToken key={token} token={token} />;
}

function ResetWithToken({ token }: { token: string }) {
  const { resetPassword } = useAuth();
  const [outcome, setOutcome] = useState<'open' | 'changed' | 'expired'>('open');

  const check = useQuery({
    queryKey: ['auth', 'reset-token', token],
    queryFn: () => isResetTokenValid(token),
    staleTime: Infinity,
    gcTime: 0, // don't keep the token in memory after leaving the page
    retry: false,
  });

  if (outcome === 'changed') {
    return (
      <CenteredCard title="Passwort geändert">
        <Alert severity="success">
          Ihr neues Passwort ist gespeichert. Sie wurden auf allen Geräten abgemeldet.
        </Alert>
        <Button component={Link} to={paths.signIn} variant="contained" fullWidth sx={{ mt: 3 }}>
          Zur Anmeldung
        </Button>
      </CenteredCard>
    );
  }

  if (outcome === 'expired' || check.data === false) {
    return <InvalidLink />;
  }

  return (
    <CenteredCard title="Neues Passwort festlegen">
      {check.isPending && <LoadingIndicator label="Link wird geprüft" />}
      {check.isError && (
        <RetryAlert
          message={errorMessage(check.error, 'Der Link konnte nicht geprüft werden.')}
          onRetry={() => void check.refetch()}
          retrying={check.isFetching}
        />
      )}
      {check.isSuccess && (
        <NewPasswordForm
          submitLabel="Passwort speichern"
          onSubmit={async ({ password }) => {
            await resetPassword(token, password);
            setOutcome('changed');
          }}
          onExpired={() => setOutcome('expired')}
        />
      )}
    </CenteredCard>
  );
}

function InvalidLink() {
  return (
    <CenteredCard title="Link ungültig">
      <Typography sx={{ color: 'planx.textSecondary' }}>
        Dieser Link ist unvollständig, abgelaufen oder wurde bereits verwendet. Öffnen Sie den Link
        aus der neuesten E-Mail noch einmal, oder fordern Sie auf der Anmeldeseite über „Passwort
        vergessen?“ einen neuen an.
      </Typography>
      <Button component={Link} to={paths.signIn} variant="contained" fullWidth sx={{ mt: 3 }}>
        Zur Anmeldung
      </Button>
    </CenteredCard>
  );
}
