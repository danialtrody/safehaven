import { Navigate, useNavigate, useParams } from 'react-router-dom';
import { Box, Button, Alert, CircularProgress } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import ShelterNeedsList from '../components/ShelterNeedsList';
import { useShelter } from '../hooks/useShelters';
import { useAuth } from '../context/AuthContext';

export default function ShelterNeedsPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();
  const isCitizen = user?.role === 'CITIZEN';
  const { shelter, loading } = useShelter(id);

  if (!id) {
    return <Navigate to="/dashboard" replace />;
  }

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (isCitizen && shelter?.is_blocked) {
    return (
      <Box sx={{ maxWidth: 600, mx: 'auto', py: 6, px: 2 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          You are blocked from viewing this shelter's needs.
        </Alert>
        <Button startIcon={<ArrowBackIcon />} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  return (
    <Box>
      <Box sx={{ maxWidth: 720, mx: 'auto', px: 2, pt: 2 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => navigate(-1)}
          sx={{ mb: 1 }}
        >
          Back
        </Button>
      </Box>
      <ShelterNeedsList shelterId={id} />
    </Box>
  );
}
