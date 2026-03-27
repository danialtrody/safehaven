import { Box, Paper, Typography, Button, CircularProgress, Alert } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import { useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useShelter } from '../hooks/useShelters';
import { useNeeds } from '../hooks/useNeeds';
import CreatePledgeForm from '../components/forms/CreatePledgeForm';

export default function CreatePledgePage() {
  const navigate = useNavigate();
  const { shelterId, needId } = useParams<{ shelterId: string; needId: string }>();
  const { shelter, loading, error } = useShelter(shelterId);
  const { needs } = useNeeds(shelterId);
  const need = needs.find((n) => n.id === needId);
  const [pledgedNeedName, setPledgedNeedName] = useState<string | null>(null);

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
        <Button variant="contained" onClick={() => navigate(`/shelters/${shelterId}/needs`)}>
          Back to Shelters
        </Button>
      </Box>
    );
  }
  return (
    <Box sx={{ maxWidth: 600, mx: 'auto', py: 2, px: 2 }}>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate(-1)} sx={{ mb: 1 }}>
        Back
      </Button>

      <Paper elevation={3} sx={{ borderRadius: 4, p: 3 }}>
        <Typography variant="h5" fontWeight={800} gutterBottom>
          Create Pledge
        </Typography>
        <Typography variant="body2" color="text.secondary">
          {shelter.name}
        </Typography>
        {need && (
          <Typography variant="body2" fontWeight={600} sx={{ mb: 3 }}>
            {need.title}
          </Typography>
        )}

        <CreatePledgeForm
          shelterId={shelter.id}
          needId={needId!}
          onSuccess={(needName) => setPledgedNeedName(needName)}
        />
      </Paper>
    </Box>
  );
}
