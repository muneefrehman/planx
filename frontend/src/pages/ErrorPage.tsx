import { isRouteErrorResponse, Link, useRouteError } from 'react-router';
import Box from '@mui/material/Box';
import Button from '@mui/material/Button';
import Stack from '@mui/material/Stack';
import Typography from '@mui/material/Typography';
import { paths } from '@/app/paths';

// Shown instead of a page when something goes wrong while loading or rendering it.
export function ErrorPage() {
  const error = useRouteError();
  console.error(error); // full details for developers in the browser console

  const message = isRouteErrorResponse(error)
    ? `${error.status} – ${error.statusText}`
    : 'Ein unerwarteter Fehler ist aufgetreten.';

  return (
    <Box sx={{ p: 4, width: '100%' }}>
      <Typography variant="h4" component="h1" sx={{ mb: 1 }}>
        Etwas ist schiefgelaufen
      </Typography>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        {message} Bitte laden Sie die Seite neu. Wenn das Problem bleibt, wenden Sie sich an den
        Support.
      </Typography>
      <Stack direction="row" spacing={2}>
        <Button variant="contained" onClick={() => window.location.reload()}>
          Seite neu laden
        </Button>
        <Button component={Link} to={paths.home}>
          Zur Startseite
        </Button>
      </Stack>
    </Box>
  );
}
