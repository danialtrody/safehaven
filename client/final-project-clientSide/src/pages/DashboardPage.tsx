import { Box, Typography, Alert, Button, CircularProgress, Container, useMediaQuery, useTheme } from '@mui/material';
import { Refresh } from '@mui/icons-material';
import { useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import DesktopSignedInNavRow from '../layouts/DesktopSignedInNavRow';
import CitizenDashboardHero from '../components/dashboard/CitizenDashboardHero';
import { usePledgedShelters } from '../hooks/useShelters';
import ManagePledgesPage from './ManagerPledgesPage';
import SheltersList from '../components/SheltersList';

function CitizenDashboard() {
  const { shelters, loading, error, refetch } = usePledgedShelters();

  return (
    <>
      <Typography color="text.secondary" sx={{ mb: 3 }}>
        Shelters you have pledged to:
      </Typography>

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 4 }}>
          <CircularProgress />
        </Box>
      )}
      {error && (
        <Box sx={{ mb: 2 }}>
          <Alert severity="error" sx={{ mb: 2 }}>
            {error.message}
          </Alert>
          <Button
            variant="contained"
            fullWidth
            startIcon={<Refresh />}
            onClick={() => refetch()}
          >
            Try Again
          </Button>
        </Box>
      )}
      {!loading && !error && shelters.length === 0 && (
        <Alert severity="info">You have not pledged to any shelter yet.</Alert>
      )}
      {!loading && !error && shelters.length > 0 && (
        <SheltersList shelters={shelters} />
      )}
    </>
  );
}

export default function DashboardPage() {
  const { user, isManager } = useAuth();
  const { pathname } = useLocation();
  const theme = useTheme();
  const isLgUp = useMediaQuery(theme.breakpoints.up('lg'));

  if (!user) return null;

  return (
    <Box>
      {isManager ? (
        <Box>
          {isLgUp && (
            <Box sx={{ width: '100%', pl: 0 }}>
              <DesktopSignedInNavRow user={user} pathname={pathname} />
            </Box>
          )}
          <Container maxWidth="lg" sx={{ pb: 4, pt: isLgUp ? 2 : 0 }}>
            <ManagePledgesPage />
          </Container>
        </Box>
      ) : (
        <Box>
          <CitizenDashboardHero />
          <Container maxWidth="lg" sx={{ pb: 4, pt: { xs: 3, sm: 4 }, px: { xs: 2, sm: 3 } }}>
            <CitizenDashboard />
          </Container>
        </Box>
      )}
    </Box>
  );
}