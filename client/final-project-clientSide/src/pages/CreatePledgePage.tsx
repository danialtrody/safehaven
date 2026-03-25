import { Box, Paper, Typography, Button, CircularProgress, Alert } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useShelter } from '../hooks/useShelter';
import CreatePledgeForm from '../components/forms/CreatePledgeForm';

export default function CreatePledgePage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { shelter, loading, error } = useShelter(id);
  const [pledgedNeedName, setPledgedNeedName] = useState<string | null>(null);
  const [createdPledge, setCreatedPledge] = useState<any>(null);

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

  if (pledgedNeedName) {
    return (
      <Box sx={{ maxWidth: 600, mx: 'auto', py: 6, px: 2, textAlign: 'center' }}>
        <CheckCircleIcon sx={{ fontSize: 72, color: 'success.main', mb: 2 }} />
        <Typography variant="h5" fontWeight={800} gutterBottom>
          Pledge Created!
        </Typography>
        <Typography variant="body1" color="text.secondary" sx={{ mb: 3 }}>
          Your pledge for <strong>{pledgedNeedName}</strong> at{' '}
          <strong>{shelter.name}</strong> has been submitted.
        </Typography>
        <Button variant="contained" onClick={() => navigate('/')}>
          Back to Shelters
        </Button>
      </Box>
    );
  }
  console.log(createdPledge)

  return (
    <Box sx={{ maxWidth: 600, mx: 'auto', py: 2, px: 2 }}>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate(-1)} sx={{ mb: 1 }}>
        Back
      </Button>

      <Paper elevation={3} sx={{ borderRadius: 4, p: 3 }}>
        <Typography variant="h5" fontWeight={800} gutterBottom>
          Create Pledge
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
          {shelter.name}
        </Typography>

        <CreatePledgeForm
          shelterId={shelter.id}
          setCreatedPledge={setCreatedPledge}
          onSuccess={(needName) => setPledgedNeedName(needName)}
        />
      </Paper>
    </Box>
  );
}
