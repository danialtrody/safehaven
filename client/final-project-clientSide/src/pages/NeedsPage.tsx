import { Box, Button, Typography, CircularProgress, Alert } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate, useParams } from 'react-router-dom';
import { useShelter } from '../hooks/useShelters';
import NeedsList from '../components/NeedsList';

export default function NeedsPage() {
  const { shelterId } = useParams<{ shelterId: string }>();
  const { shelter, loading, error } = useShelter(shelterId);
  const navigate = useNavigate();

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !shelter) {
    return (
      <Box sx={{ maxWidth: 600, mx: 'auto', py: 6, px: 2 }}>
        <Alert severity="error">{error?.message ?? 'Shelter not found'}</Alert>
        <Button startIcon={<ArrowBackIcon />} sx={{ mt: 2 }} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 600, mx: 'auto', py: 2, px: 2 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
        <Button startIcon={<ArrowBackIcon />} onClick={() => navigate(-1)}>
          Back
        </Button>
        <Button variant="outlined" size="small" onClick={() => navigate(`/shelters/${shelterId}/pledges`)}>
          My Pledges
        </Button>
      </Box>

      <Typography variant="h5" fontWeight={800} gutterBottom>
        {shelter.name}
      </Typography>


      <NeedsList shelterId={shelter.id} />
    </Box>
  );
}
