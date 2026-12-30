import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import Typography from '@mui/material/Typography';
import { InvitationList, InviteForm } from '@/features/invitations';
import type { ManagedOrganization } from '../api/organizationsApi';

interface AdminInvitationsDialogProps {
  organization: ManagedOrganization;
  onClose: () => void;
}

/** Invite the first Admin of an organization. The Admin then invites everyone else. */
export default function AdminInvitationsDialog({
  organization,
  onClose,
}: AdminInvitationsDialogProps) {
  return (
    <Dialog open onClose={onClose} fullWidth maxWidth="sm">
      <DialogTitle sx={{ overflowWrap: 'anywhere' }}>
        Admins einladen: {organization.name}
      </DialogTitle>
      <DialogContent>
        {organization.active ? (
          <InviteForm organizationId={organization.id} />
        ) : (
          <Alert severity="info">
            Diese Organisation ist deaktiviert. Aktivieren Sie sie, um Einladungen zu verschicken.
          </Alert>
        )}
        <Typography
          component="h3"
          sx={{ mt: 3, mb: 1, fontWeight: 600, color: 'planx.textPrimary' }}
        >
          Offene Einladungen
        </Typography>
        <InvitationList organizationId={organization.id} />
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Schließen</Button>
      </DialogActions>
    </Dialog>
  );
}
