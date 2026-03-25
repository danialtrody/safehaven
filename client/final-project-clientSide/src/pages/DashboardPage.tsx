import { Box, Typography, Paper, Chip, Alert, Button, CircularProgress } from '@mui/material';
import { HomeWork, Person, CheckCircleOutline, Refresh, PlaylistAddCheckOutlined } from '@mui/icons-material';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import SheltersList from '../components/SheltersList';
import { useShelters } from '../hooks/useShelters';

export default function DashboardPage() {
  const { user, isManager } = useAuth();
  const { shelters, loading, error, refetch } = useShelters();

  if (!user) return null;

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 6, px: 2 }}>
      <Paper elevation={3} sx={{ p: 4, width: '100%',  borderRadius: 2, textAlign: 'center' }}>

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

        {isManager && !user.shelter_id && (
          <Alert severity="warning" sx={{ textAlign: 'left', mb: 2 }}>
            No shelter is linked to this session. Log out and log in again so &quot;Create need&quot; and &quot;View My Shelter&quot; work.
          </Alert>
        )}
        {isManager && user.shelter_id && (
          <Button
            component={Link}
            to={`/shelters/${user.shelter_id}/needs/new`}
            variant="contained"
            color="secondary"
            startIcon={<PlaylistAddCheckOutlined />}
            sx={{ mb: 2 }}
            fullWidth
          >
            Create a new need for your shelter
          </Button>
        )}
        {isManager ? (
          <Alert
            severity="success"
            icon={<CheckCircleOutline />}
            sx={{ textAlign: 'left' }}
          >
            Your shelter is registered and active. Use Create need above or open your shelter page.
          </Alert>
        ) : (
          <>
            <Typography color="text.secondary" sx={{ mb: 3 }}>
              You are registered as a citizen. You can browse and request shelters.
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
            {!loading && !error && <SheltersList shelters={shelters} />}
          </>
        )}
      </Paper>
    </Box>
  );
}