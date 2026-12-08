import { useState } from 'react';
import type { FormEvent } from 'react';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';
import Dialog from '@mui/material/Dialog';
import CircularProgress from '@mui/material/CircularProgress';
import MailOutlineRoundedIcon from '@mui/icons-material/MailOutlineRounded';
import MarkEmailReadOutlinedIcon from '@mui/icons-material/MarkEmailReadOutlined';
import { useAuth } from '../hooks/useAuth';
import SignInField from './SignInField';

interface ForgotPasswordProps {
  open: boolean;
  onClose: () => void;
  initialEmail: string;
}

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

const size = {
  width: 420,
  radius: 20,
  title: 22,
  text: 14,
  buttonHeight: 44,
};

// Shared button styles
const primaryButton = {
  flex: 1,
  height: size.buttonHeight,
  gap: 1.25,
  borderRadius: '15px',
  bgcolor: 'planx.textPrimary',
  color: 'planx.pageBg',
  fontFamily: 'inherit',
  fontSize: 15,
  transition: 'opacity 150ms',
  '&:hover': { opacity: 0.9 },
  '&.Mui-disabled': { opacity: 0.6 },
};

const secondaryButton = {
  flex: 1,
  height: size.buttonHeight,
  borderRadius: '15px',
  border: '1px solid',
  borderColor: 'planx.inputBorder',
  color: 'planx.textPrimary',
  fontFamily: 'inherit',
  fontSize: 15,
  '&:hover': { bgcolor: 'planx.navHoverBg' },
};

export default function ForgotPassword({ open, onClose, initialEmail }: ForgotPasswordProps) {
  const { requestPasswordReset } = useAuth();
  const [email, setEmail] = useState(initialEmail);
  const [emailError, setEmailError] = useState('');
  const [loading, setLoading] = useState(false);
  const [sent, setSent] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    // The dialog is rendered outside the page, but React still passes events up
    // to the sign-in form. This stops it from submitting that form too.
    event.stopPropagation();
    if (loading) return;

    const value = email.trim();
    if (!value) {
      setEmailError('Bitte gib deine E-Mail-Adresse ein.');
      return;
    }
    if (!EMAIL_PATTERN.test(value)) {
      setEmailError('Bitte gib eine gültige E-Mail-Adresse ein.');
      return;
    }

    setLoading(true);
    try {
      await requestPasswordReset(value);
      setSent(true);
    } catch {
      setEmailError('Das hat nicht geklappt. Bitte versuche es erneut.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog
      open={open}
      onClose={loading ? undefined : onClose}
      slotProps={{
        paper: {
          sx: (theme) => ({
            width: size.width,
            maxWidth: 'calc(100% - 48px)',
            m: 0,
            p: 4,
            borderRadius: `${size.radius}px`,
            border: '1px solid',
            borderColor: 'planx.signInFrameBorder',
            bgcolor: 'planx.signInFrameBg',
            backgroundImage: 'none',
            boxShadow: (theme.vars || theme).palette.planx.signInFrameShadow,
          }),
        },
      }}
    >
      {sent ? (
        // Confirmation
        <Stack spacing={2.5} sx={{ alignItems: 'center', textAlign: 'center' }}>
          <Box
            sx={(theme) => ({
              width: 56,
              height: 56,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              borderRadius: '15px',
              bgcolor: 'planx.iconBoxBg',
              boxShadow: (theme.vars || theme).palette.planx.iconBoxShadow,
              color: 'planx.textPrimary',
            })}
          >
            <MarkEmailReadOutlinedIcon sx={{ fontSize: 28 }} />
          </Box>
          <Typography sx={{ fontSize: size.title, color: 'planx.textPrimary' }}>
            Prüfe dein Postfach
          </Typography>
          <Typography sx={{ fontSize: size.text, color: 'planx.textSecondary' }}>
            Wenn ein Konto mit <b>{email.trim()}</b> existiert, haben wir dir einen Link zum
            Zurücksetzen deines Passworts gesendet.
          </Typography>
          <ButtonBase onClick={onClose} sx={{ ...primaryButton, width: '100%', flex: 'none' }}>
            Zurück zur Anmeldung
          </ButtonBase>
        </Stack>
      ) : (
        // Request form
        <Stack component="form" noValidate onSubmit={handleSubmit} spacing={3}>
          <Box>
            <Typography sx={{ fontSize: size.title, color: 'planx.textPrimary', mb: 1 }}>
              Passwort zurücksetzen
            </Typography>
            <Typography sx={{ fontSize: size.text, color: 'planx.textSecondary' }}>
              Gib die E-Mail-Adresse deines Kontos ein. Wir senden dir einen Link, mit dem du ein
              neues Passwort festlegen kannst.
            </Typography>
          </Box>

          <SignInField
            id="reset-email"
            label="E-Mail"
            type="email"
            icon={<MailOutlineRoundedIcon />}
            value={email}
            onChange={(value) => {
              setEmail(value);
              setEmailError('');
            }}
            placeholder="name@beispiel.de"
            autoComplete="email"
            autoFocus
            errorText={emailError}
          />

          <Stack direction="row" spacing={1.5}>
            <ButtonBase onClick={onClose} disabled={loading} sx={secondaryButton}>
              Abbrechen
            </ButtonBase>
            <ButtonBase type="submit" disabled={loading} sx={primaryButton}>
              {loading && <CircularProgress size={16} thickness={5} sx={{ color: 'inherit' }} />}
              {loading ? 'Senden …' : 'Link senden'}
            </ButtonBase>
          </Stack>
        </Stack>
      )}
    </Dialog>
  );
}
