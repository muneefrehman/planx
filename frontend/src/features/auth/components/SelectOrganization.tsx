import { useState } from 'react';
import { Navigate, useLocation, useNavigate } from 'react-router';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Card from '@mui/material/Card';
import CircularProgress from '@mui/material/CircularProgress';
import List from '@mui/material/List';
import ListItemButton from '@mui/material/ListItemButton';
import ListItemIcon from '@mui/material/ListItemIcon';
import ListItemText from '@mui/material/ListItemText';
import Typography from '@mui/material/Typography';
import ApartmentRoundedIcon from '@mui/icons-material/ApartmentRounded';
import CheckRoundedIcon from '@mui/icons-material/CheckRounded';
import { paths } from '@/app/paths';
import { useAuth } from '../hooks/useAuth';
import { roleLabels } from '../roleLabels';

interface RedirectState {
  from?: { pathname: string };
}

/** After login (several organizations) or from the profile menu: choose the organization to work in. */
export default function SelectOrganization() {
  const { user, organization, organizations, needsOrganization, selectOrganization, signOut } =
    useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [pendingId, setPendingId] = useState<string | null>(null);
  const [error, setError] = useState('');

  const from = (location.state as RedirectState | null)?.from?.pathname;
  const target = from && from !== paths.selectOrganization ? from : paths.home;

  // Nothing to choose: straight into the app
  if (!needsOrganization && organizations.length <= 1) {
    return <Navigate to={paths.home} replace />;
  }

  const choose = async (organizationId: string) => {
    if (organizationId === organization?.id) {
      navigate(target, { replace: true });
      return;
    }
    setPendingId(organizationId);
    setError('');
    try {
      await selectOrganization(organizationId);
      navigate(target, { replace: true });
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Die Organisation konnte nicht gewählt werden.');
      setPendingId(null);
    }
  };

  return (
    <Box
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
          sx={{ fontWeight: 700, color: 'planx.textPrimary' }}
        >
          Organisation wählen
        </Typography>
        <Typography sx={{ mt: 1, color: 'planx.textSecondary' }}>
          {user?.name}, Sie sind mehreren Organisationen zugeordnet. In welcher möchten Sie
          arbeiten?
        </Typography>

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        <List sx={{ mt: 2, display: 'grid', gap: 1 }}>
          {organizations.map((option) => (
            <ListItemButton
              key={option.id}
              onClick={() => void choose(option.id)}
              disabled={pendingId !== null}
              selected={option.id === organization?.id}
              sx={{ border: '1px solid', borderColor: 'planx.inputBorder', borderRadius: '10px' }}
            >
              <ListItemIcon>
                <ApartmentRoundedIcon />
              </ListItemIcon>
              <ListItemText primary={option.name} secondary={roleLabels[option.role]} />
              {pendingId === option.id && <CircularProgress size={20} />}
              {pendingId === null && option.id === organization?.id && (
                <CheckRoundedIcon color="primary" />
              )}
            </ListItemButton>
          ))}
        </List>

        <Button onClick={() => void signOut()} disabled={pendingId !== null} sx={{ mt: 2 }}>
          Abmelden
        </Button>
      </Card>
    </Box>
  );
}
