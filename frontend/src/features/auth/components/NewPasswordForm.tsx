import { useState } from 'react';
import type { FormEvent } from 'react';
import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import Checkbox from '@mui/material/Checkbox';
import FormControlLabel from '@mui/material/FormControlLabel';
import Stack from '@mui/material/Stack';
import FormField from '@/components/FormField';
import { errorMessage, errorStatus } from '@/lib/api-errors';

// Only for quick feedback. The backend checks all rules (PasswordPolicy).
const MIN_LENGTH = 12;

interface NewPasswordFormProps {
  /** New people also enter their name. */
  askForName?: boolean;
  submitLabel: string;
  /** Sends the data to the backend. fullName is empty unless askForName is set. */
  onSubmit: (input: { fullName: string; password: string }) => Promise<void>;
  /** The link expired or was used while the form was open. */
  onExpired: () => void;
}

/** Choose a password after opening a link from an e-mail: password reset or invitation. */
export default function NewPasswordForm({
  askForName = false,
  submitLabel,
  onSubmit,
  onExpired,
}: NewPasswordFormProps) {
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [repeated, setRepeated] = useState('');
  const [visible, setVisible] = useState(false);
  const [saving, setSaving] = useState(false);
  const [nameError, setNameError] = useState('');
  const [passwordError, setPasswordError] = useState('');
  const [repeatedError, setRepeatedError] = useState('');
  const [formError, setFormError] = useState('');

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    const nameMissing = askForName && fullName.trim() === '';
    const tooShort = password.length < MIN_LENGTH;
    const different = password !== repeated;
    setNameError(nameMissing ? 'Bitte geben Sie Ihren Namen ein.' : '');
    setPasswordError(
      tooShort ? `Das Passwort muss mindestens ${MIN_LENGTH} Zeichen lang sein.` : '',
    );
    setRepeatedError(!tooShort && different ? 'Die Passwörter stimmen nicht überein.' : '');
    setFormError('');
    if (nameMissing || tooShort || different) return;

    setSaving(true);
    try {
      await onSubmit({ fullName: fullName.trim(), password });
    } catch (error) {
      const message = errorMessage(error, 'Das Passwort konnte nicht gespeichert werden.');
      if (errorStatus(error) === 410) {
        onExpired();
      } else if (errorStatus(error) === 400) {
        setPasswordError(message); // e.g. too easy to guess
      } else {
        setFormError(message);
      }
    } finally {
      setSaving(false);
    }
  };

  const type = visible ? 'text' : 'password';

  return (
    <Stack component="form" onSubmit={handleSubmit} noValidate spacing={2}>
      {formError && <Alert severity="error">{formError}</Alert>}
      {askForName && (
        <FormField
          label="Vor- und Nachname"
          value={fullName}
          onChange={(event) => setFullName(event.target.value)}
          error={nameError !== ''}
          helperText={nameError}
          autoComplete="name"
          slotProps={{ htmlInput: { maxLength: 200 } }}
          autoFocus
          fullWidth
        />
      )}
      <FormField
        label="Neues Passwort"
        type={type}
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        error={passwordError !== ''}
        helperText={
          passwordError ||
          `Mindestens ${MIN_LENGTH} Zeichen. Gut geeignet sind mehrere zufällige Wörter.`
        }
        autoComplete="new-password"
        autoFocus={!askForName}
        fullWidth
      />
      <FormField
        label="Neues Passwort wiederholen"
        type={type}
        value={repeated}
        onChange={(event) => setRepeated(event.target.value)}
        error={repeatedError !== ''}
        helperText={repeatedError}
        autoComplete="new-password"
        fullWidth
      />
      <FormControlLabel
        control={
          <Checkbox checked={visible} onChange={(event) => setVisible(event.target.checked)} />
        }
        label="Passwort anzeigen"
      />
      <Button type="submit" variant="contained" loading={saving} fullWidth>
        {submitLabel}
      </Button>
    </Stack>
  );
}
