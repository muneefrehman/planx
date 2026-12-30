import Card from '@mui/material/Card';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { InvitationList, InviteForm } from '@/features/invitations';

/** For Admins: invite people to the organization. Later also the list of all users. */
export function BenutzerPage() {
  return (
    <Stack spacing={3} sx={{ width: '100%', maxWidth: 900, py: 2 }}>
      <title>Benutzer · PlanX</title>
      <Card variant="outlined" sx={{ p: { xs: 2, sm: 3 }, borderRadius: '15px' }}>
        <Typography component="h2" variant="h6" sx={{ mb: 2, color: 'planx.textPrimary' }}>
          Person einladen
        </Typography>
        <InviteForm />
      </Card>
      <Card variant="outlined" sx={{ p: { xs: 2, sm: 3 }, borderRadius: '15px' }}>
        <Typography component="h2" variant="h6" sx={{ mb: 2, color: 'planx.textPrimary' }}>
          Offene Einladungen
        </Typography>
        <InvitationList />
      </Card>
    </Stack>
  );
}
