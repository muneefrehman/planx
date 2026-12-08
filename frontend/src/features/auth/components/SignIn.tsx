import { useState } from 'react';
import type { FormEvent } from 'react';
import Box from '@mui/material/Box';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import ButtonBase from '@mui/material/ButtonBase';
import CircularProgress from '@mui/material/CircularProgress';
import MailOutlineRoundedIcon from '@mui/icons-material/MailOutlineRounded';
import LockOutlinedIcon from '@mui/icons-material/LockOutlined';
import VisibilityOutlinedIcon from '@mui/icons-material/VisibilityOutlined';
import VisibilityOffOutlinedIcon from '@mui/icons-material/VisibilityOffOutlined';
import ErrorOutlineRoundedIcon from '@mui/icons-material/ErrorOutlineRounded';
import { useAuth } from '../hooks/useAuth';
import ColorModeSwitch from '@/app/theme/ColorModeSwitch';
import SignInField from './SignInField';
import ForgotPassword from './ForgotPassword';
import photo from '@/assets/signin-placeholder.jpg';
import logoFull from '@/assets/logo.svg';

const size = {
  frameMaxWidth: 1080,
  frameMaxHeight: 680,
  frameRadius: 20,
  pageGap: 24,
  bannerHeight: 200, // photo height on tablets
  logoWidth: 170,
  logoHeight: 44,
  logoInset: 32,
  phoneLogoWidth: 130,
  phoneLogoHeight: 34,
  formMaxWidth: 380,
  title: 32,
  phoneTitle: 26,
  subtitle: 15,
  buttonHeight: 48,
};

// Colors the full logo through a CSS mask (color comes from bgcolor)
const logoMask = {
  maskImage: `url(${logoFull})`,
  maskSize: 'contain',
  maskRepeat: 'no-repeat',
  maskPosition: 'left center',
  WebkitMaskImage: `url(${logoFull})`,
  WebkitMaskSize: 'contain',
  WebkitMaskRepeat: 'no-repeat',
  WebkitMaskPosition: 'left center',
};

const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

interface FieldErrors {
  email?: string;
  password?: string;
}

function validate(email: string, password: string): FieldErrors {
  const errors: FieldErrors = {};
  if (!email.trim()) {
    errors.email = 'Bitte gib deine E-Mail-Adresse ein.';
  } else if (!EMAIL_PATTERN.test(email.trim())) {
    errors.email = 'Bitte gib eine gültige E-Mail-Adresse ein.';
  }
  if (!password) {
    errors.password = 'Bitte gib dein Passwort ein.';
  }
  return errors;
}

export default function SignIn() {
  const { signIn } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [formError, setFormError] = useState('');
  const [forgotOpen, setForgotOpen] = useState(false);
  const [forgotKey, setForgotKey] = useState(0); // gives the dialog a fresh start each time

  const openForgotPassword = () => {
    setForgotKey((key) => key + 1);
    setForgotOpen(true);
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault(); // stop the browser from reloading the page
    if (loading) return;

    const errors = validate(email, password);
    setFieldErrors(errors);
    setFormError('');
    if (errors.email || errors.password) return;

    setLoading(true);
    try {
      await signIn(email.trim(), password);
      // Success: the router switches to the dashboard on its own
    } catch (error) {
      setFormError(
        error instanceof Error
          ? error.message
          : 'Anmeldung fehlgeschlagen. Bitte versuche es erneut.',
      );
      setLoading(false);
    }
  };

  // Typing in a field clears that field's error and the form error
  const handleEmailChange = (value: string) => {
    setEmail(value);
    setFieldErrors((current) => ({ ...current, email: undefined }));
    setFormError('');
  };

  const handlePasswordChange = (value: string) => {
    setPassword(value);
    setFieldErrors((current) => ({ ...current, password: undefined }));
    setFormError('');
  };

  return (
    // Page
    <Box
      sx={(theme) => ({
        position: 'relative',
        minHeight: '100dvh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        p: { xs: 2, sm: 3 },
        background: (theme.vars || theme).palette.planx.signInPageBg,
      })}
    >
      <title>Anmelden · PlanX</title>

      {/* D / L switch, top right of the page (desktop only) */}
      <Box
        sx={{
          position: 'absolute',
          top: size.pageGap,
          right: size.pageGap,
          display: { xs: 'none', md: 'block' },
        }}
      >
        <ColorModeSwitch />
      </Box>

      {/* Frame */}
      <Box
        sx={(theme) => ({
          width: '100%',
          maxWidth: { xs: 480, sm: 560, md: size.frameMaxWidth },
          height: {
            xs: 'auto',
            md: `min(${size.frameMaxHeight}px, calc(100dvh - ${size.pageGap * 2}px))`,
          },
          display: 'grid',
          gridTemplateColumns: { xs: '1fr', md: '1fr 1fr' },
          gridTemplateRows: { sm: `${size.bannerHeight}px auto`, md: 'none' },
          borderRadius: `${size.frameRadius}px`,
          border: '1px solid',
          borderColor: 'planx.signInFrameBorder',
          bgcolor: 'planx.signInFrameBg',
          boxShadow: (theme.vars || theme).palette.planx.signInFrameShadow,
          overflow: 'hidden',
        })}
      >
        {/* Photo: hidden on phones, banner on tablets, left half on desktop */}
        <Box
          sx={{
            display: { xs: 'none', sm: 'block' },
            position: 'relative',
            backgroundImage: `url(${photo})`,
            backgroundSize: 'cover',
            backgroundPosition: { sm: 'center 30%', md: 'center' },
          }}
        >
          <Box
            sx={(theme) => ({
              position: 'absolute',
              inset: 0,
              background: (theme.vars || theme).palette.planx.signInPhotoOverlay,
            })}
          />
          <Box
            role="img"
            aria-label="PlanX AZAV"
            sx={{
              position: 'absolute',
              top: size.logoInset,
              left: size.logoInset,
              width: size.logoWidth,
              height: size.logoHeight,
              bgcolor: 'planx.signInPhotoLogo',
              ...logoMask,
            }}
          />
        </Box>

        {/* Heading and form */}
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            px: { xs: 3, sm: 6, md: 5, lg: 6 },
            py: { xs: 4, sm: 5, md: 0 },
          }}
        >
          <Stack
            component="form"
            noValidate
            onSubmit={handleSubmit}
            sx={{ width: '100%', maxWidth: size.formMaxWidth, gap: 3 }}
          >
            {/* Top row below desktop: logo (phone only) and D / L switch */}
            <Box
              sx={{
                display: { xs: 'flex', md: 'none' },
                alignItems: 'center',
                justifyContent: { xs: 'space-between', sm: 'flex-end' },
              }}
            >
              <Box
                role="img"
                aria-label="PlanX AZAV"
                sx={{
                  display: { xs: 'block', sm: 'none' },
                  width: size.phoneLogoWidth,
                  height: size.phoneLogoHeight,
                  bgcolor: 'planx.logoColor',
                  ...logoMask,
                }}
              />
              <ColorModeSwitch />
            </Box>

            <Box>
              <Typography
                sx={{
                  fontSize: { xs: size.phoneTitle, sm: size.title },
                  color: 'planx.textPrimary',
                  mb: 1,
                }}
              >
                Willkommen bei PlanX
              </Typography>
              <Typography sx={{ fontSize: size.subtitle, color: 'planx.textSecondary' }}>
                Deine Plattform für Coaching, Planung und Dokumentation.
              </Typography>
            </Box>

            <SignInField
              id="email"
              label="E-Mail"
              type="email"
              icon={<MailOutlineRoundedIcon />}
              value={email}
              onChange={handleEmailChange}
              placeholder="name@beispiel.de"
              autoComplete="email"
              autoFocus
              errorText={fieldErrors.email}
            />

            <Box>
              <SignInField
                id="password"
                label="Passwort"
                type={showPassword ? 'text' : 'password'}
                icon={<LockOutlinedIcon />}
                value={password}
                onChange={handlePasswordChange}
                placeholder="••••••••"
                autoComplete="current-password"
                errorText={fieldErrors.password}
                endAdornment={
                  <ButtonBase
                    onClick={() => setShowPassword((shown) => !shown)}
                    aria-label={showPassword ? 'Passwort verbergen' : 'Passwort anzeigen'}
                    sx={{ borderRadius: '8px', p: 0.5 }}
                  >
                    {showPassword ? <VisibilityOffOutlinedIcon /> : <VisibilityOutlinedIcon />}
                  </ButtonBase>
                }
              />
              <Box sx={{ display: 'flex', justifyContent: 'flex-end', mt: 1 }}>
                <ButtonBase
                  onClick={openForgotPassword}
                  sx={{
                    fontFamily: 'inherit',
                    fontSize: 13,
                    color: 'planx.textSecondary',
                    borderRadius: '6px',
                    px: 0.5,
                    py: { xs: 0.75, sm: 0 }, // bigger tap area on phones
                    '&:hover': {
                      color: 'planx.textPrimary',
                      textDecoration: 'underline',
                    },
                  }}
                >
                  Passwort vergessen?
                </ButtonBase>
              </Box>
            </Box>

            {/* Error from the (simulated) server */}
            {formError && (
              <Box
                role="alert"
                sx={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 1,
                  px: 2,
                  py: 1.25,
                  borderRadius: '12px',
                  border: '1px solid',
                  borderColor: 'error.main',
                  color: 'error.main',
                  fontSize: 14,
                }}
              >
                <ErrorOutlineRoundedIcon sx={{ fontSize: 20, flexShrink: 0 }} />
                {formError}
              </Box>
            )}

            <ButtonBase
              type="submit"
              disabled={loading}
              sx={{
                height: size.buttonHeight,
                gap: 1.5,
                borderRadius: '15px',
                bgcolor: 'planx.textPrimary',
                color: 'planx.pageBg',
                fontFamily: 'inherit',
                fontSize: 16,
                transition: 'opacity 150ms',
                '&:hover': { opacity: 0.9 },
                '&.Mui-disabled': { opacity: 0.6 },
              }}
            >
              {loading && <CircularProgress size={18} thickness={5} sx={{ color: 'inherit' }} />}
              {loading ? 'Anmelden …' : 'Anmelden'}
            </ButtonBase>
          </Stack>
        </Box>
      </Box>

      <ForgotPassword
        key={forgotKey}
        open={forgotOpen}
        onClose={() => setForgotOpen(false)}
        initialEmail={email}
      />
    </Box>
  );
}
