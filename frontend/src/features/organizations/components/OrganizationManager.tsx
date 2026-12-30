import { useState } from 'react';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogContentText from '@mui/material/DialogContentText';
import DialogTitle from '@mui/material/DialogTitle';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import LoadingIndicator from '@/components/LoadingIndicator';
import RetryAlert from '@/components/RetryAlert';
import { errorMessage } from '@/lib/api-errors';
import type { ManagedOrganization } from '../api/organizationsApi';
import { useOrganizations, useSetOrganizationActive } from '../hooks/useOrganizations';
import AdminInvitationsDialog from './AdminInvitationsDialog';
import OrganizationDialog from './OrganizationDialog';

const dateFormat = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium' });

/** Which dialog is open, and for which organization. */
type OpenDialog =
  | { type: 'create' }
  | { type: 'edit' | 'invite' | 'deactivate'; organization: ManagedOrganization }
  | null;

/** For the PlanX team: all organizations, with everything that can be done with them. */
export default function OrganizationManager() {
  const organizations = useOrganizations();
  const setActive = useSetOrganizationActive();
  const [dialog, setDialog] = useState<OpenDialog>(null);
  const closeDialog = () => setDialog(null);

  if (organizations.isPending) {
    return <LoadingIndicator label="Organisationen werden geladen" />;
  }
  if (organizations.isError) {
    return (
      <RetryAlert
        message={errorMessage(
          organizations.error,
          'Die Organisationen konnten nicht geladen werden.',
        )}
        onRetry={() => void organizations.refetch()}
        retrying={organizations.isFetching}
      />
    );
  }

  return (
    <Stack spacing={2}>
      <Button
        variant="contained"
        onClick={() => setDialog({ type: 'create' })}
        sx={{ alignSelf: 'flex-start' }}
      >
        Neue Organisation
      </Button>
      {setActive.isError && (
        <Alert severity="error">
          {errorMessage(setActive.error, 'Das hat leider nicht funktioniert.')}
        </Alert>
      )}

      {organizations.data.length === 0 ? (
        <Typography sx={{ color: 'planx.textSecondary' }}>
          Es gibt noch keine Organisationen.
        </Typography>
      ) : (
        <Box component="ul" sx={{ m: 0, p: 0, listStyle: 'none' }}>
          {organizations.data.map((organization) => (
            <Box
              component="li"
              key={organization.id}
              sx={{
                display: 'flex',
                flexWrap: 'wrap',
                alignItems: 'center',
                gap: 1,
                py: 1.5,
                borderTop: '1px solid',
                borderColor: 'divider',
              }}
            >
              <Box sx={{ flex: '1 1 260px', minWidth: 0 }}>
                <Typography
                  sx={{ fontWeight: 600, color: 'planx.textPrimary', overflowWrap: 'anywhere' }}
                >
                  {organization.name}
                </Typography>
                <Typography variant="body2" sx={{ color: 'planx.textSecondary' }}>
                  {organization.plan?.name ?? 'Kein Tarif'} · {userCount(organization)} · angelegt
                  am {dateFormat.format(new Date(organization.createdAt))}
                </Typography>
              </Box>
              {!organization.active && <Chip label="Deaktiviert" color="warning" size="small" />}
              <Button
                onClick={() => setDialog({ type: 'invite', organization })}
                aria-label={`Admins für ${organization.name} einladen`}
              >
                Admins einladen
              </Button>
              <Button
                onClick={() => setDialog({ type: 'edit', organization })}
                aria-label={`${organization.name} bearbeiten`}
              >
                Bearbeiten
              </Button>
              <Button
                color={organization.active ? 'error' : 'primary'}
                onClick={() =>
                  organization.active
                    ? setDialog({ type: 'deactivate', organization })
                    : setActive.mutate({ id: organization.id, active: true })
                }
                loading={setActive.isPending && setActive.variables.id === organization.id}
                aria-label={`${organization.name} ${organization.active ? 'deaktivieren' : 'aktivieren'}`}
              >
                {organization.active ? 'Deaktivieren' : 'Aktivieren'}
              </Button>
            </Box>
          ))}
        </Box>
      )}

      {dialog?.type === 'create' && (
        // A new organization has no users yet, so continue with inviting its first Admin
        <OrganizationDialog
          onClose={closeDialog}
          onSaved={(organization) => setDialog({ type: 'invite', organization })}
        />
      )}
      {dialog?.type === 'edit' && (
        <OrganizationDialog
          organization={dialog.organization}
          onClose={closeDialog}
          onSaved={closeDialog}
        />
      )}
      {dialog?.type === 'invite' && (
        <AdminInvitationsDialog organization={dialog.organization} onClose={closeDialog} />
      )}
      {dialog?.type === 'deactivate' && (
        <Dialog open onClose={closeDialog}>
          <DialogTitle>Organisation deaktivieren?</DialogTitle>
          <DialogContent>
            <DialogContentText sx={{ overflowWrap: 'anywhere' }}>
              Alle Benutzer von „{dialog.organization.name}“ werden sofort abgemeldet und können
              nicht mehr in dieser Organisation arbeiten. Es werden keine Daten gelöscht. Sie können
              die Organisation jederzeit wieder aktivieren.
            </DialogContentText>
          </DialogContent>
          <DialogActions>
            <Button onClick={closeDialog}>Abbrechen</Button>
            <Button
              color="error"
              onClick={() => {
                setActive.mutate({ id: dialog.organization.id, active: false });
                closeDialog();
              }}
            >
              Deaktivieren
            </Button>
          </DialogActions>
        </Dialog>
      )}
    </Stack>
  );
}

/** "3 von 10 Benutzern", or "3 Benutzer" without a limit. */
function userCount({ userCount, plan }: ManagedOrganization): string {
  return plan?.maxUsers ? `${userCount} von ${plan.maxUsers} Benutzern` : `${userCount} Benutzer`;
}
