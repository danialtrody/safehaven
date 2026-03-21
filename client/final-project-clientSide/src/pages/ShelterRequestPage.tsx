import { Box, Typography } from '@mui/material';
import { useLocation, Navigate } from 'react-router-dom';
import ShelterForm from '../components/forms/ShelterForm';

export default function ShelterRequestPage() {
  const location = useLocation();
  const managerId = location.state?.managerId as string | undefined;

  if (!managerId) {
    return <Navigate to="/register" replace />;
  }

  return (
    <Box sx={{ minHeight: 'calc(100vh - 64px)', bgcolor: '#f0f2f5' }}>
      <Typography variant="h6" align="center" pt={3} color="text.secondary">
        Step 2 of 2 — Register Your Shelter
      </Typography>
      <ShelterForm managerId={managerId} />
    </Box>
  );
}
