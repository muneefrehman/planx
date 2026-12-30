import { useState } from 'react';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Chip from '@mui/material/Chip';
import CircularProgress from '@mui/material/CircularProgress';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogContentText from '@mui/material/DialogContentText';
import DialogTitle from '@mui/material/DialogTitle';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { roleLabels } from '@/features/auth';
import { errorMessage } from '@/lib/api-errors';
import type { Invitation } from '../api/invitationsApi';
import {
  useInvitations,
  useResendInvitation,
  useWithdrawInvitation,
} from '../hooks/useInvitations';

const dateFormat = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium' });

interface InvitationListProps {
  /** Only for the PlanX team: shows the invited Admins of this organization. */
  organizationId?: string;
}

export default function InvitationList({ organizationId }: InvitationListProps) {
  const invitations = useInvitations(organizationId);
  const resend = useResendInvitation(organizationId);
  const withdraw = useWithdrawInvitation();
  const [toWithdraw, setToWithdraw] = useState<Invitation | null>(null);

  if (invitations.isPending) {
    return (
      <Box
        role="status"
        aria-label="Einladungen werden geladen"
        sx={{ display: 'grid', placeItems: 'center', py: 4 }}
      >
        <CircularProgress />
      </Box>
    );
  }

  if (invitations.isError) {
    return (
      <Alert
        severity="error"
        action={
          <Button
            color="inherit"
            onClick={() => void invitations.refetch()}
            loading={invitations.isFetching}
          >
            Erneut versuchen
          </Button>
        }
      >
        {errorMessage(invitations.error, 'Die Einladungen konnten nicht geladen werden.')}
      </Alert>
    );
  }

  // Only one of the two messages is shown at a time
  const handleResend = (invitation: Invitation) => {
    withdraw.reset();
    resend.mutate(invitation.id);
  };

  const handleWithdraw = (invitation: Invitation) => {
    setToWithdraw(null);
    resend.reset();
    withdraw.mutate(invitation.id);
  };

  const actionError = resend.error ?? withdraw.error;

  return (
    <Stack spacing={2}>
      {actionError && (
        <Alert severity="error">
          {errorMessage(actionError, 'Das hat leider nicht funktioniert.')}
        </Alert>
      )}
      {resend.isSuccess && (
        <Alert severity="success">
          Die Einladung an {resend.data.email} wird noch einmal verschickt.
        </Alert>
      )}

      {invitations.data.length === 0 ? (
        <Typography sx={{ color: 'planx.textSecondary' }}>
          Es gibt keine offenen Einladungen.
        </Typography>
      ) : (
        <Box component="ul" sx={{ m: 0, p: 0, listStyle: 'none' }}>
          {invitations.data.map((invitation) => (
            <Box
              component="li"
              key={invitation.id}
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
              <Box sx={{ flex: '1 1 240px', minWidth: 0 }}>
                <Typography
                  sx={{ fontWeight: 600, color: 'planx.textPrimary', overflowWrap: 'anywhere' }}
                >
                  {invitation.email}
                </Typography>
                <Typography variant="body2" sx={{ color: 'planx.textSecondary' }}>
                  {roleLabels[invitation.role]} ·{' '}
                  {invitation.expired ? 'abgelaufen am' : 'gültig bis'}{' '}
                  {dateFormat.format(new Date(invitation.expiresAt))}
                </Typography>
              </Box>
              {invitation.expired && <Chip label="Abgelaufen" color="warning" size="small" />}
              <Button
                onClick={() => handleResend(invitation)}
                loading={resend.isPending && resend.variables === invitation.id}
                aria-label={`Einladung an ${invitation.email} erneut senden`}
              >
                Erneut senden
              </Button>
              <Button
                color="error"
                onClick={() => setToWithdraw(invitation)}
                loading={withdraw.isPending && withdraw.variables === invitation.id}
                aria-label={`Einladung an ${invitation.email} zurückziehen`}
              >
                Zurückziehen
              </Button>
            </Box>
          ))}
        </Box>
      )}

      <Dialog open={toWithdraw !== null} onClose={() => setToWithdraw(null)}>
        <DialogTitle>Einladung zurückziehen?</DialogTitle>
        <DialogContent>
          <DialogContentText>
            {toWithdraw?.email} kann die Einladung danach nicht mehr annehmen. Sie können die Person
            später erneut einladen.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setToWithdraw(null)}>Abbrechen</Button>
          <Button color="error" onClick={() => toWithdraw && handleWithdraw(toWithdraw)}>
            Zurückziehen
          </Button>
        </DialogActions>
      </Dialog>
    </Stack>
  );
}
