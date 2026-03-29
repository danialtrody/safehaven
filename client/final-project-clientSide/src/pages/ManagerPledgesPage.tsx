import { useEffect, useState } from 'react';
import { Box, Typography, CircularProgress, Alert, FormControl, InputLabel, MenuItem, Select, type SelectChangeEvent } from '@mui/material';
import { useShelter } from '../hooks/useShelters';
import { useShelterPledgesInfinite } from '../hooks/usePledges';
import PledgesList from '../components/PledgesList';
import FilterSelectApplyRow, { filterSelectFirstSx, filterSelectSecondSx } from '../components/filters/FilterSelectApplyRow';
import { categoryApi } from '../api/category';
import type { CategoryResponse, PledgeStatus } from '../types';
import { pledgeStatusLabel } from '../utils/pledgeDisplay';
import { useAuth } from '../context/AuthContext';

const STATUSES: PledgeStatus[] = ['ACTIVE', 'PENDING', 'FULFILLED', 'CANCELLED', 'DECLINED', 'EXPIRED'];

/** MUI Select does not show the label when value is "" — use a sentinel for "All". */
const FILTER_ALL = '__all__' as const;

export default function ManagePledgesPage() {
  const {user} = useAuth()
  const id = user?.shelter_id
  const [statusDraft, setStatusDraft] = useState<PledgeStatus | typeof FILTER_ALL>(FILTER_ALL);
  const [categoryDraft, setCategoryDraft] = useState<string>(FILTER_ALL);
  const [appliedStatus, setAppliedStatus] = useState<PledgeStatus | undefined>(undefined);
  const [appliedCategory, setAppliedCategory] = useState<string | undefined>(undefined);
  const [categories, setCategories] = useState<CategoryResponse[]>([]);

  useEffect(() => {
    categoryApi.list().then((res) => setCategories(res.categories)).catch(() => {});
  }, []);

  const { shelter, loading: shelterLoading, error: shelterError } = useShelter(id);
  const { pledges, loading: pledgesLoading, error: pledgesError, hasMore, loadMore, updatePledge } = useShelterPledgesInfinite(id, appliedStatus, appliedCategory);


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
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 600, mx: 'auto', py: 2, px: 2 }}>
      <Typography variant="h5" fontWeight={800} gutterBottom>
        All Pledges
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {shelter.name}
      </Typography>

      <FilterSelectApplyRow
        onApply={() => {
          setAppliedStatus(statusDraft === FILTER_ALL ? undefined : (statusDraft as PledgeStatus));
          setAppliedCategory(categoryDraft === FILTER_ALL ? undefined : categoryDraft);
        }}
        first={
          <FormControl size="small" sx={filterSelectFirstSx}>
            <InputLabel id="manager-status-filter">Status</InputLabel>
            <Select
              labelId="manager-status-filter"
              label="Status"
              value={statusDraft}
              onChange={(e: SelectChangeEvent) =>
                setStatusDraft(e.target.value as PledgeStatus | typeof FILTER_ALL)
              }
              MenuProps={{ PaperProps: { style: { maxHeight: 240 } } }}
            >
              <MenuItem value={FILTER_ALL}>All</MenuItem>
              {STATUSES.map((s) => (
                <MenuItem key={s} value={s}>{pledgeStatusLabel(s)}</MenuItem>
              ))}
            </Select>
          </FormControl>
        }
        second={
          <FormControl size="small" sx={filterSelectSecondSx}>
            <InputLabel id="manager-category-filter">Category</InputLabel>
            <Select
              labelId="manager-category-filter"
              label="Category"
              value={categoryDraft}
              onChange={(e: SelectChangeEvent) => setCategoryDraft(e.target.value)}
              MenuProps={{ PaperProps: { style: { maxHeight: 240 } } }}
            >
              <MenuItem value={FILTER_ALL}>All</MenuItem>
              {categories.map((c) => (
                <MenuItem key={c.id} value={c.id}>{c.name}</MenuItem>
              ))}
            </Select>
          </FormControl>
        }
      />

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
