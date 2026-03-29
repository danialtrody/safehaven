import { Box, Typography, Paper, Chip, Alert, Button, CircularProgress, Container } from '@mui/material';
import { HomeWork, Person, CheckCircleOutline, Refresh } from '@mui/icons-material';
import { useAuth } from '../context/AuthContext';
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

  if (!user) return null;

  return (
    <Box>
      {/* Welcome section */}
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
        <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 700, borderRadius: 2, textAlign: 'center' }}>
          <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 1, mb: 3 }}>
            <Box sx={{ bgcolor: isManager ? 'warning.main' : 'primary.main', borderRadius: '50%', p: 1.5, display: 'flex' }}>
              {isManager ? <HomeWork sx={{ color: 'white' }} /> : <Person sx={{ color: 'white' }} />}
            </Box>
            <Typography variant="h5" fontWeight={700}>
              Welcome, {user.full_name}
            </Typography>
            <Chip
              label={user.role}
              color={isManager ? 'warning' : 'primary'}
              size="small"
            />
          </Box>

          {isManager && (
            <Alert severity="success" icon={<CheckCircleOutline />} sx={{ textAlign: 'left' }}>
              Your shelter is registered and active. Open <strong>View My Shelter</strong> in the menu to create needs or edit your shelter.
            </Alert>
          )}
        </Paper>
      </Box>

      {/* Content section */}
      {isManager ? (
        <Container maxWidth="lg" sx={{ pb: 4 }}>
          <ManagePledgesPage showBack={false} />
        </Container>
      ) : (
        <Container maxWidth="lg" sx={{ pb: 4 }}>
          <CitizenDashboard />
        </Container>
      )}
    </Box>
  );
}