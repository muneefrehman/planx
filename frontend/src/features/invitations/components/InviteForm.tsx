import { useState } from 'react';
import type { FormEvent } from 'react';
import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import MenuItem from '@mui/material/MenuItem';
import Stack from '@mui/material/Stack';
import FormField from '@/components/FormField';
import { roleLabels } from '@/features/auth';
import type { MembershipRole } from '@/features/auth';
import { errorMessage, errorStatus } from '@/lib/api-errors';
import { useSendInvitation } from '../hooks/useInvitations';

const roles = Object.keys(roleLabels) as MembershipRole[];

interface InviteFormProps {
  /** Only for the PlanX team: invites an Admin to this organization. */
  organizationId?: string;
}

export default function InviteForm({ organizationId }: InviteFormProps) {
  const [email, setEmail] = useState('');
  const [role, setRole] = useState<MembershipRole>('COACH');
  const [emailMissing, setEmailMissing] = useState(false);
  const send = useSendInvitation(organizationId);

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    const trimmed = email.trim();
    setEmailMissing(trimmed === '');
    if (trimmed === '') {
      send.reset(); // hide the message about the previous invitation
      return;
    }
    send.mutate({ email: trimmed, role }, { onSuccess: () => setEmail('') });
  };

  const message = send.isError
    ? errorMessage(send.error, 'Die Einladung konnte nicht verschickt werden.')
    : '';
  // 400 is about the address, everything else (e.g. already invited) about the invitation
  const invalidInput = send.isError && errorStatus(send.error) === 400;
  const emailError = emailMissing
    ? 'Bitte geben Sie eine E-Mail-Adresse ein.'
    : invalidInput
      ? message
      : '';

  return (
    <Stack component="form" onSubmit={handleSubmit} noValidate spacing={2}>
      <Stack
        direction={{ xs: 'column', sm: 'row' }}
        spacing={2}
        useFlexGap
        sx={{ alignItems: { sm: 'flex-start' } }}
      >
        <FormField
          label="E-Mail-Adresse"
          type="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          error={emailError !== ''}
          helperText={emailError}
          autoComplete="off"
          fullWidth
        />
        {!organizationId && (
          <FormField
            select
            label="Rolle"
            value={role}
            onChange={(event) => setRole(event.target.value as MembershipRole)}
            sx={{ minWidth: 180 }}
          >
            {roles.map((option) => (
              <MenuItem key={option} value={option}>
                {roleLabels[option]}
              </MenuItem>
            ))}
          </FormField>
        )}
        <Button
          type="submit"
          variant="contained"
          loading={send.isPending}
          sx={{ mt: { sm: '24px' }, px: 4 }}
        >
          Einladen
        </Button>
      </Stack>
      {send.isError && !invalidInput && <Alert severity="error">{message}</Alert>}
      {send.isSuccess && !emailMissing && (
        <Alert severity="success">Die Einladung an {send.data.email} wird verschickt.</Alert>
      )}
    </Stack>
  );
}
