import { useState } from 'react';
import type { FormEvent } from 'react';
import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import Dialog from '@mui/material/Dialog';
import DialogActions from '@mui/material/DialogActions';
import DialogContent from '@mui/material/DialogContent';
import DialogTitle from '@mui/material/DialogTitle';
import MenuItem from '@mui/material/MenuItem';
import Stack from '@mui/material/Stack';
import FormField from '@/components/FormField';
import LoadingIndicator from '@/components/LoadingIndicator';
import RetryAlert from '@/components/RetryAlert';
import { errorMessage, fieldErrors } from '@/lib/api-errors';
import type { ManagedOrganization, Plan } from '../api/organizationsApi';
import { usePlans, useSaveOrganization } from '../hooks/useOrganizations';

interface OrganizationDialogProps {
  /** The organization to change, or undefined to create a new one. */
  organization?: ManagedOrganization;
  onClose: () => void;
  onSaved: (organization: ManagedOrganization) => void;
}

export default function OrganizationDialog({
  organization,
  onClose,
  onSaved,
}: OrganizationDialogProps) {
  const [name, setName] = useState(organization?.name ?? '');
  const [planCode, setPlanCode] = useState(organization?.plan?.code ?? '');
  const [submitted, setSubmitted] = useState(false);
  const plans = usePlans();
  const save = useSaveOrganization(organization?.id);

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    setSubmitted(true);
    if (name.trim() === '' || planCode === '') {
      save.reset(); // hide the message about the previous attempt
      return;
    }
    save.mutate({ name: name.trim(), planCode }, { onSuccess: onSaved });
  };

  const serverErrors = fieldErrors(save.error);
  const nameError =
    submitted && name.trim() === ''
      ? 'Bitte geben Sie einen Namen ein.'
      : (serverErrors.name ?? '');
  const planError =
    submitted && planCode === '' ? 'Bitte wählen Sie einen Tarif.' : (serverErrors.planCode ?? '');
  const otherError = save.isError && !serverErrors.name && !serverErrors.planCode;

  return (
    <Dialog open onClose={save.isPending ? undefined : onClose} fullWidth maxWidth="xs">
      <form onSubmit={handleSubmit} noValidate>
        <DialogTitle>{organization ? 'Organisation bearbeiten' : 'Neue Organisation'}</DialogTitle>
        <DialogContent>
          {plans.isPending && <LoadingIndicator label="Tarife werden geladen" />}
          {plans.isError && (
            <RetryAlert
              message={errorMessage(plans.error, 'Die Tarife konnten nicht geladen werden.')}
              onRetry={() => void plans.refetch()}
              retrying={plans.isFetching}
            />
          )}
          {plans.data && (
            <Stack spacing={2}>
              <FormField
                label="Name"
                value={name}
                onChange={(event) => setName(event.target.value)}
                error={nameError !== ''}
                helperText={nameError}
                slotProps={{ htmlInput: { maxLength: 200 } }}
                autoComplete="off"
                autoFocus
                fullWidth
              />
              <FormField
                select
                label="Tarif"
                value={planCode}
                onChange={(event) => setPlanCode(event.target.value)}
                error={planError !== ''}
                helperText={planError}
                fullWidth
              >
                {plans.data.map((plan) => (
                  <MenuItem key={plan.code} value={plan.code}>
                    {plan.name} ({userLimit(plan)})
                  </MenuItem>
                ))}
              </FormField>
              {otherError && (
                <Alert severity="error">
                  {errorMessage(save.error, 'Die Organisation konnte nicht gespeichert werden.')}
                </Alert>
              )}
            </Stack>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={onClose} disabled={save.isPending}>
            Abbrechen
          </Button>
          <Button type="submit" variant="contained" loading={save.isPending} disabled={!plans.data}>
            {organization ? 'Speichern' : 'Anlegen'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
}

function userLimit(plan: Plan): string {
  return plan.maxUsers === null ? 'unbegrenzt' : `bis ${plan.maxUsers} Benutzer`;
}
