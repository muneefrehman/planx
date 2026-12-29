import { useState } from 'react';
import type { FormEvent } from 'react';
import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';
import Checkbox from '@mui/material/Checkbox';
import FormControlLabel from '@mui/material/FormControlLabel';
import Stack from '@mui/material/Stack';
import TextField from '@mui/material/TextField';
import { errorMessage, errorStatus } from '@/lib/api-errors';
import { useAuth } from '../hooks/useAuth';

// Only for quick feedback. The backend checks all rules (PasswordPolicy).
const MIN_LENGTH = 12;

interface ResetPasswordFormProps {
  token: string;
  onChanged: () => void;
  /** The link expired or was used while the form was open. */
  onExpired: () => void;
}

export default function ResetPasswordForm({ token, onChanged, onExpired }: ResetPasswordFormProps) {
  const { resetPassword } = useAuth();
  const [password, setPassword] = useState('');
  const [repeated, setRepeated] = useState('');
  const [visible, setVisible] = useState(false);
  const [saving, setSaving] = useState(false);
  const [passwordError, setPasswordError] = useState('');
  const [repeatedError, setRepeatedError] = useState('');
  const [formError, setFormError] = useState('');

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    const tooShort = password.length < MIN_LENGTH;
    const different = password !== repeated;
    setPasswordError(
      tooShort ? `Das Passwort muss mindestens ${MIN_LENGTH} Zeichen lang sein.` : '',
    );
    setRepeatedError(!tooShort && different ? 'Die Passwörter stimmen nicht überein.' : '');
    setFormError('');
    if (tooShort || different) return;

    setSaving(true);
    try {
      await resetPassword(token, password);
      onChanged();
    } catch (error) {
      setSaving(false);
      const message = errorMessage(error, 'Das Passwort konnte nicht gespeichert werden.');
      if (errorStatus(error) === 410) {
        onExpired();
      } else if (errorStatus(error) === 400) {
        setPasswordError(message); // e.g. too easy to guess
      } else {
        setFormError(message);
      }
    }
  };

  const type = visible ? 'text' : 'password';

  return (
    <Stack component="form" onSubmit={handleSubmit} noValidate spacing={2}>
      {formError && <Alert severity="error">{formError}</Alert>}
      <TextField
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
        autoFocus
        fullWidth
      />
      <TextField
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
        Passwort speichern
      </Button>
    </Stack>
  );
}
