import { Link, useNavigate } from 'react-router';
import { useMutation, useQuery } from '@tanstack/react-query';
import Alert from '@mui/material/Alert';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { paths } from '@/app/paths';
import CenteredCard from '@/components/CenteredCard';
import LoadingIndicator from '@/components/LoadingIndicator';
import RetryAlert from '@/components/RetryAlert';
import { roleLabels, useAuth } from '@/features/auth';
import { errorMessage } from '@/lib/api-errors';
import { acceptReceivedInvitation, fetchReceivedInvitations } from '../api/receivedInvitationsApi';

/** For people who already have an account: accept invitations from other organizations. */
export default function ReceivedInvitations() {
  const { user, organization, refreshSession, signOut } = useAuth();
  const navigate = useNavigate();

  const invitations = useQuery({
    queryKey: ['received-invitations'],
    queryFn: fetchReceivedInvitations,
  });

  const accept = useMutation({
    mutationFn: async (id: string) => {
      await acceptReceivedInvitation(id);
      await refreshSession(); // the new organization is part of the session data
    },
    // Shows the picker, or the dashboard if this is the user's only organization
    onSuccess: () => navigate(paths.selectOrganization, { replace: true }),
    onError: () => invitations.refetch(), // e.g. withdrawn in the meantime
  });

  return (
    <CenteredCard title="Ihre Einladungen">
      {accept.isError && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {errorMessage(accept.error, 'Die Einladung konnte nicht angenommen werden.')}
        </Alert>
      )}

      {invitations.isPending && <LoadingIndicator label="Einladungen werden geladen" />}
      {invitations.isError && (
        <RetryAlert
          message={errorMessage(invitations.error, 'Die Einladungen konnten nicht geladen werden.')}
          onRetry={() => void invitations.refetch()}
          retrying={invitations.isFetching}
        />
      )}
      {invitations.data?.length === 0 && (
        <Typography sx={{ color: 'planx.textSecondary' }}>
          Für {user?.email} gibt es keine offenen Einladungen. Wurden Sie unter einer anderen
          Adresse eingeladen, melden Sie sich bitte ab und mit dieser Adresse wieder an.
        </Typography>
      )}
      {invitations.data?.map((invitation) => (
        <Box
          key={invitation.id}
          sx={{
            display: 'flex',
            flexWrap: 'wrap',
            alignItems: 'center',
            gap: 1.5,
            p: 2,
            mb: 1.5,
            border: '1px solid',
            borderColor: 'planx.inputBorder',
            borderRadius: '10px',
          }}
        >
          <Box sx={{ flex: '1 1 180px', minWidth: 0 }}>
            <Typography
              sx={{ fontWeight: 600, color: 'planx.textPrimary', overflowWrap: 'anywhere' }}
            >
              {invitation.organizationName}
            </Typography>
            <Typography variant="body2" sx={{ color: 'planx.textSecondary' }}>
              Ihre Rolle: {roleLabels[invitation.role]}
            </Typography>
          </Box>
          <Button
            variant="contained"
            onClick={() => accept.mutate(invitation.id)}
            loading={accept.isPending && accept.variables === invitation.id}
            disabled={accept.isPending}
            aria-label={`Einladung von ${invitation.organizationName} annehmen`}
          >
            Annehmen
          </Button>
        </Box>
      ))}

      <Stack direction="row" spacing={1} sx={{ mt: 2 }}>
        {(organization || user?.superAdmin) && (
          <Button component={Link} to={paths.home}>
            Zur App
          </Button>
        )}
        <Button onClick={() => void signOut()}>Abmelden</Button>
      </Stack>
    </CenteredCard>
  );
}
