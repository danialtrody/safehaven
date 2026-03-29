import { Box, Paper, Typography, Button, CircularProgress, Alert, Chip, Divider, Stack } from '@mui/material';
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
          Back to Shelter Needs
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
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          {shelter.name}
        </Typography>

        {need && (
          <Box sx={{ bgcolor: 'grey.50', borderRadius: 2, p: 2, mb: 3 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 1, mb: 1 }}>
              <Typography variant="subtitle1" fontWeight={700}>{need.title}</Typography>
              <Box sx={{ display: 'flex', gap: 0.5, flexShrink: 0 }}>
                <Chip label={need.priority} size="small"
                  color={need.priority === 'CRITICAL' ? 'error' : need.priority === 'HIGH' ? 'warning' : need.priority === 'NORMAL' ? 'info' : 'default'}
                  sx={{ fontWeight: 600 }} />
                <Chip
                  label={need.current_quantity >= need.quantity_needed ? 'FULFILLED' : (need.current_quantity + need.quantity_pledged) >= need.quantity_needed ? 'IN PROGRESS' : 'OPEN'}
                  size="small" variant="outlined"
                  color={need.current_quantity >= need.quantity_needed ? 'success' : (need.current_quantity + need.quantity_pledged) >= need.quantity_needed ? 'warning' : 'default'}
                  sx={{ fontWeight: 600 }} />
              </Box>
            </Box>
            {need.description && (
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>{need.description}</Typography>
            )}
            <Divider sx={{ my: 1 }} />
            <Stack spacing={0.25}>
              <Typography variant="body2" color="text.secondary"><strong>Needed:</strong> {need.quantity_needed}</Typography>
              <Typography variant="body2" color="text.secondary"><strong>Pledged:</strong> {need.quantity_pledged}</Typography>
              <Typography variant="body2" color="text.secondary"><strong>On hand:</strong> {need.current_quantity}</Typography>
            </Stack>
          </Box>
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
