import { useEffect, useState } from 'react';
import type { ReactNode } from 'react';
import { Link, useLocation, useNavigate } from 'react-router';
import { useQuery } from '@tanstack/react-query';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Card from '@mui/material/Card';
import CircularProgress from '@mui/material/CircularProgress';
import Typography from '@mui/material/Typography';
import { paths } from '@/app/paths';
import { errorMessage } from '@/lib/api-errors';
import { isResetTokenValid } from '../api/authApi';
import ResetPasswordForm from './ResetPasswordForm';

/** The link in the e-mail ends with "#token=...". */
function tokenFromHash(hash: string): string | null {
  return new URLSearchParams(hash.slice(1)).get('token');
}

/** Opened from the link in the password reset e-mail. */
export default function ResetPassword() {
  const location = useLocation();
  const navigate = useNavigate();
  const hashToken = tokenFromHash(location.hash);
  const [token, setToken] = useState(hashToken);
  const [outcome, setOutcome] = useState<'open' | 'changed' | 'expired'>('open');

  // A newer link was opened in the same tab: start again with that one
  if (hashToken && hashToken !== token) {
    setToken(hashToken);
    setOutcome('open');
  }

  // Take the token out of the address bar and the browser history. From here on it's only in memory.
  useEffect(() => {
    if (hashToken) {
      navigate(paths.resetPassword, { replace: true });
    }
  }, [hashToken, navigate]);

  const check = useQuery({
    queryKey: ['auth', 'reset-token', token],
    queryFn: () => isResetTokenValid(token ?? ''),
    enabled: token !== null,
    staleTime: Infinity,
    gcTime: 0, // don't keep the token in memory after leaving the page
    retry: false,
  });

  if (outcome === 'changed') {
    return (
      <Frame title="Passwort geändert">
        <Alert severity="success">
          Ihr neues Passwort ist gespeichert. Sie wurden auf allen Geräten abgemeldet.
        </Alert>
        <Button component={Link} to={paths.signIn} variant="contained" fullWidth sx={{ mt: 3 }}>
          Zur Anmeldung
        </Button>
      </Frame>
    );
  }

  if (token === null || outcome === 'expired' || check.data === false) {
    return (
      <Frame title="Link ungültig">
        <Typography sx={{ color: 'planx.textSecondary' }}>
          Dieser Link ist unvollständig, abgelaufen oder wurde bereits verwendet. Öffnen Sie den
          Link aus der neuesten E-Mail noch einmal, oder fordern Sie auf der Anmeldeseite über
          „Passwort vergessen?“ einen neuen an.
        </Typography>
        <Button component={Link} to={paths.signIn} variant="contained" fullWidth sx={{ mt: 3 }}>
          Zur Anmeldung
        </Button>
      </Frame>
    );
  }

  if (check.isError) {
    return (
      <Frame title="Neues Passwort festlegen">
        <Alert severity="error">
          {errorMessage(check.error, 'Der Link konnte nicht geprüft werden.')}
        </Alert>
        <Button
          onClick={() => void check.refetch()}
          loading={check.isFetching}
          variant="contained"
          fullWidth
          sx={{ mt: 3 }}
        >
          Erneut versuchen
        </Button>
      </Frame>
    );
  }

  if (check.isPending) {
    return (
      <Frame title="Neues Passwort festlegen">
        <Box
          role="status"
          aria-label="Link wird geprüft"
          sx={{ display: 'grid', placeItems: 'center', py: 4 }}
        >
          <CircularProgress />
        </Box>
      </Frame>
    );
  }

  return (
    <Frame title="Neues Passwort festlegen">
      <ResetPasswordForm
        key={token}
        token={token}
        onChanged={() => setOutcome('changed')}
        onExpired={() => setOutcome('expired')}
      />
    </Frame>
  );
}

function Frame({ title, children }: { title: string; children: ReactNode }) {
  return (
    <Box
      component="main"
      sx={{
        minHeight: '100dvh',
        display: 'grid',
        placeItems: 'center',
        p: 2,
        bgcolor: 'planx.pageBg',
      }}
    >
      <Card
        variant="outlined"
        sx={{ width: '100%', maxWidth: 460, p: { xs: 2.5, sm: 4 }, borderRadius: '15px' }}
      >
        <Typography
          component="h1"
          variant="h5"
          sx={{ mb: 2, fontWeight: 700, color: 'planx.textPrimary' }}
        >
          {title}
        </Typography>
        {children}
      </Card>
    </Box>
  );
}
