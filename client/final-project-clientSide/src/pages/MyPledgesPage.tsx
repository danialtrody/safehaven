import { useEffect, useState } from 'react';
import { Box, Button, Typography, CircularProgress, Alert, FormControl, InputLabel, MenuItem, Select, Stack, type SelectChangeEvent } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate, useParams } from 'react-router-dom';
import { useShelter } from '../hooks/useShelters';
import { useMyPledgesInfinite } from '../hooks/usePledges';
import PledgesList from '../components/PledgesList';
import { categoryApi } from '../api/category';
import type { CategoryResponse, PledgeStatus } from '../types';

const STATUSES: PledgeStatus[] = ['ACTIVE', 'PENDING', 'FULFILLED', 'CANCELLED', 'DECLINED', 'EXPIRED'];

export default function MyPledgesPage() {
  const { shelterId } = useParams<{ shelterId: string }>();
  const navigate = useNavigate();
  const [statusDraft, setStatusDraft] = useState<PledgeStatus | ''>('');
  const [categoryDraft, setCategoryDraft] = useState('');
  const [appliedStatus, setAppliedStatus] = useState<PledgeStatus | undefined>(undefined);
  const [appliedCategory, setAppliedCategory] = useState<string | undefined>(undefined);
  const [categories, setCategories] = useState<CategoryResponse[]>([]);

  useEffect(() => {
    categoryApi.list().then((res) => setCategories(res.categories)).catch(() => {});
  }, []);

  const { shelter, loading: shelterLoading, error: shelterError } = useShelter(shelterId);
  const { pledges, loading: pledgesLoading, error: pledgesError, hasMore, loadMore, updatePledge } = useMyPledgesInfinite(shelterId, appliedStatus, appliedCategory);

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
        My Pledges
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {shelter.name}
      </Typography>

      <Stack direction="row" spacing={1} sx={{ mb: 2 }} alignItems="center" flexWrap="wrap">
        <FormControl size="small" sx={{ width: 140 }}>
          <InputLabel id="pledge-status-filter">Status</InputLabel>
          <Select
            labelId="pledge-status-filter"
            label="Status"
            value={statusDraft}
            onChange={(e: SelectChangeEvent) => setStatusDraft(e.target.value as PledgeStatus | '')}
          >
            <MenuItem value="">All</MenuItem>
            {STATUSES.map((s) => (
              <MenuItem key={s} value={s}>{s === 'FULFILLED' ? 'CONFIRMED' : s}</MenuItem>
            ))}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ width: 150 }}>
          <InputLabel id="pledge-category-filter">Category</InputLabel>
          <Select
            labelId="pledge-category-filter"
            label="Category"
            value={categoryDraft}
            onChange={(e: SelectChangeEvent) => setCategoryDraft(e.target.value)}
          >
            <MenuItem value="">All</MenuItem>
            {categories.map((c) => (
              <MenuItem key={c.id} value={c.id}>{c.name}</MenuItem>
            ))}
          </Select>
        </FormControl>
        <Button
          variant="contained"
          size="small"
          onClick={() => {
            setAppliedStatus(statusDraft === '' ? undefined : statusDraft as PledgeStatus);
            setAppliedCategory(categoryDraft === '' ? undefined : categoryDraft);
          }}
        >
          Apply
        </Button>
      </Stack>

      <PledgesList
        pledges={pledges}
        loading={pledgesLoading}
        error={pledgesError}
        hasMore={hasMore}
        onLoadMore={loadMore}
        role="CITIZEN"
        shelterId={shelterId}
        onStatusUpdated={updatePledge}
      />
    </Box>
  );
}
