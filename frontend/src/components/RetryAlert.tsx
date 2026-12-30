import Alert from '@mui/material/Alert';
import Button from '@mui/material/Button';

interface RetryAlertProps {
  message: string;
  onRetry: () => void;
  retrying: boolean;
}

/** Something couldn't be loaded: shows why and lets the user try again. */
export default function RetryAlert({ message, onRetry, retrying }: RetryAlertProps) {
  return (
    <>
      <Alert severity="error">{message}</Alert>
      <Button onClick={onRetry} loading={retrying} variant="contained" fullWidth sx={{ mt: 3 }}>
        Erneut versuchen
      </Button>
    </>
  );
}
