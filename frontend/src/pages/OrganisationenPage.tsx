import Box from '@mui/material/Box';
import Card from '@mui/material/Card';
import { OrganizationManager } from '@/features/organizations';

/** Only for the PlanX team (Super Admin): manage the organizations that use PlanX. */
export function OrganisationenPage() {
  return (
    <Box sx={{ width: '100%', maxWidth: 1100, py: 2 }}>
      <title>Organisationen · PlanX</title>
      <Card variant="outlined" sx={{ p: { xs: 2, sm: 3 }, borderRadius: '15px' }}>
        <OrganizationManager />
      </Card>
    </Box>
  );
}
