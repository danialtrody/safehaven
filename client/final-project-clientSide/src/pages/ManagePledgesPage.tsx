import { Box, Button, Typography, CircularProgress, Alert } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate, useParams } from 'react-router-dom';
import { useShelter } from '../hooks/useShelter';
import { useShelterPledges } from '../hooks/usePledges';
import PledgesList from '../components/PledgesList';

export default function ManagePledgesPage() {
  const { shelterId } = useParams<{ shelterId: string }>();
  const navigate = useNavigate();
  const { shelter, loading: shelterLoading, error: shelterError } = useShelter(shelterId);
  const { pledges, loading: pledgesLoading, error: pledgesError } = useShelterPledges(shelterId);

  if (shelterLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (shelterError || !shelter) {
    return (
      <Box sx={{ maxWidth: 600, mx: 'auto', py: 6, px: 2 }}>
        <Alert severity="error">{shelterError?.message ?? 'Shelter not found'}</Alert>
        <Button startIcon={<ArrowBackIcon />} sx={{ mt: 2 }} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 600, mx: 'auto', py: 2, px: 2 }}>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate(-1)} sx={{ mb: 1 }}>
        Back
      </Button>

      <Typography variant="h5" fontWeight={800} gutterBottom>
        All Pledges
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
        {shelter.name}
      </Typography>

      <PledgesList pledges={pledges} loading={pledgesLoading} error={pledgesError} />
    </Box>
  );
}
