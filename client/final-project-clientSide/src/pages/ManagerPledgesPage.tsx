import { useState } from 'react';
import { Box, Button, Typography, CircularProgress, Alert, ToggleButton, ToggleButtonGroup } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate} from 'react-router-dom';
import { useShelter } from '../hooks/useShelters';
import { useShelterPledgesInfinite } from '../hooks/usePledges';
import PledgesList from '../components/PledgesList';
import type { PledgeStatus } from '../types';
import { useAuth } from '../context/AuthContext';

const STATUSES: PledgeStatus[] = ['ACTIVE', 'PENDING', 'FULFILLED', 'CANCELLED', 'EXPIRED', 'DECLINED'];

export default function ManagePledgesPage() {
  const {user} = useAuth()
  const id = user?.shelter_id
  const navigate = useNavigate();
  const [statusFilter, setStatusFilter] = useState<PledgeStatus | undefined>(undefined);

  const { shelter, loading: shelterLoading, error: shelterError } = useShelter(id);
  const { pledges, loading: pledgesLoading, error: pledgesError, hasMore, loadMore, updatePledge } = useShelterPledgesInfinite(id, statusFilter);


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
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {shelter.name}
      </Typography>

      <ToggleButtonGroup
        value={statusFilter ?? 'ALL'}
        exclusive
        size="small"
        sx={{ flexWrap: 'wrap', mb: 2 }}
        onChange={(_, val) => setStatusFilter(val === 'ALL' ? undefined : val as PledgeStatus)}
      >
        <ToggleButton value="ALL">All</ToggleButton>
        {STATUSES.map((s) => (
          <ToggleButton key={s} value={s}>{s}</ToggleButton>
        ))}
      </ToggleButtonGroup>

      <PledgesList
        pledges={pledges}
        loading={pledgesLoading}
        error={pledgesError}
        hasMore={hasMore}
        onLoadMore={loadMore}
        role="MANAGER"
        shelterId={id}
        onStatusUpdated={updatePledge}
      />
    </Box>
  );
}
