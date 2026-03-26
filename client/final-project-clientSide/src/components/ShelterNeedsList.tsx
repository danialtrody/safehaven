import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Stack,
  Typography,
  type SelectChangeEvent,
} from '@mui/material';
import { Inventory2Outlined } from '@mui/icons-material';
import { needApi } from '../api/need';
import type { NeedCategory, NeedPriority, NeedResponse } from '../types';

const PRIORITIES: NeedPriority[] = ['LOW', 'NORMAL', 'HIGH', 'CRITICAL'];

function isNeedPriority(value: string | null): value is NeedPriority {
  return value !== null && (PRIORITIES as readonly string[]).includes(value);
}

function priorityChipColor(priority: NeedPriority): 'default' | 'info' | 'warning' | 'error' {
  switch (priority) {
    case 'LOW':
      return 'default';
    case 'NORMAL':
      return 'info';
    case 'HIGH':
      return 'warning';
    case 'CRITICAL':
      return 'error';
    default:
      return 'default';
  }
}

export type ShelterNeedsListProps = {
  shelterId: string;
};

export default function ShelterNeedsList({ shelterId }: ShelterNeedsListProps) {
  const [searchParams, setSearchParams] = useSearchParams();
  const [needs, setNeeds] = useState<NeedResponse[]>([]);
  const [categories, setCategories] = useState<NeedCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [total, setTotal] = useState(0);
  /** Page size comes from the API response (`NeedsListResponse.limit`), not from the client. */
  const [pageSize, setPageSize] = useState(20);

  const page = useMemo(() => {
    const n = parseInt(searchParams.get('page') ?? '1', 10);
    return Number.isFinite(n) && n >= 1 ? n : 1;
  }, [searchParams]);

  const priorityFilter = useMemo((): NeedPriority | '' => {
    const raw = searchParams.get('priority');
    return isNeedPriority(raw) ? raw : '';
  }, [searchParams]);

  const categoryFilter = useMemo(() => searchParams.get('category_id') ?? '', [searchParams]);

  const categoryNameById = useMemo(() => {
    const map = new Map<string, string>();
    for (const c of categories) {
      map.set(c.id, c.name);
    }
    return map;
  }, [categories]);

  const updateQuery = useCallback(
    (patch: Record<string, string | null>) => {
      const next = new URLSearchParams(searchParams);
      for (const [key, value] of Object.entries(patch)) {
        if (value === null || value === '') {
          next.delete(key);
        } else {
          next.set(key, value);
        }
      }
      setSearchParams(next);
    },
    [searchParams, setSearchParams],
  );

  useEffect(() => {
    if (!searchParams.get('limit')) return;
    const next = new URLSearchParams(searchParams);
    next.delete('limit');
    setSearchParams(next, { replace: true });
  }, [searchParams, setSearchParams]);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setLoading(true);
      setError(null);
      try {
        const res = await needApi.listShelterNeeds(shelterId, {
          page,
          ...(priorityFilter ? { priority: priorityFilter } : {}),
          ...(categoryFilter ? { category_id: categoryFilter } : {}),
        });
        if (!cancelled) {
          setNeeds(res.needs ?? []);
          setCategories(res.categories ?? []);
          setTotal(res.total ?? 0);
          const lim = res.limit;
          if (typeof lim === 'number' && lim > 0) {
            setPageSize(lim);
          }
        }
      } catch (e) {
        if (!cancelled) {
          setNeeds([]);
          setCategories([]);
          setTotal(0);
          setError(
            e instanceof Error && e.message.trim() ? e.message.trim() : 'Could not load needs',
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [shelterId, page, priorityFilter, categoryFilter]);

  const totalPages = Math.max(1, Math.ceil(total / Math.max(1, pageSize)));

  const handlePriorityChange = (event: SelectChangeEvent<string>) => {
    const value = event.target.value;
    updateQuery({
      priority: value === '' ? null : value,
      page: '1',
    });
  };

  const handleCategoryChange = (event: SelectChangeEvent<string>) => {
    const value = event.target.value;
    updateQuery({
      category_id: value === '' ? null : value,
      page: '1',
    });
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
      <Paper elevation={3} sx={{ p: { xs: 2, sm: 4 }, width: '100%', maxWidth: 720, borderRadius: 2 }}>
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
          <Box sx={{ bgcolor: 'primary.main', borderRadius: '50%', p: 1.5, mb: 1, display: 'flex' }}>
            <Inventory2Outlined sx={{ color: 'white' }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>
            Shelter needs
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5, textAlign: 'center' }}>
            Requested items and quantities for this shelter.
          </Typography>
        </Box>

        <Stack
          direction={{ xs: 'column', sm: 'row' }}
          spacing={2}
          sx={{ mb: 3 }}
          useFlexGap
        >
          <FormControl size="small" sx={{ minWidth: 160, flex: 1 }}>
            <InputLabel id="need-filter-priority">Priority</InputLabel>
            <Select
              labelId="need-filter-priority"
              label="Priority"
              value={priorityFilter}
              onChange={handlePriorityChange}
              disabled={loading}
            >
              <MenuItem value="">All priorities</MenuItem>
              {PRIORITIES.map((p) => (
                <MenuItem key={p} value={p}>
                  {p}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 180, flex: 1 }}>
            <InputLabel id="need-filter-category">Category</InputLabel>
            <Select
              labelId="need-filter-category"
              label="Category"
              value={categoryFilter}
              onChange={handleCategoryChange}
              disabled={loading && categories.length === 0}
            >
              <MenuItem value="">All categories</MenuItem>
              {categories.map((c) => (
                <MenuItem key={c.id} value={c.id}>
                  {c.name}
                </MenuItem>
              ))}
            </Select>
          </FormControl>
        </Stack>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setError(null)}>
            {error}
          </Alert>
        )}

        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 6 }}>
            <CircularProgress />
          </Box>
        )}

        {!loading && !error && needs.length === 0 && (
          <Alert severity="info" sx={{ borderRadius: 2 }}>
            No needs match the current filters, or this shelter has not posted any needs yet.
          </Alert>
        )}

        {!loading && needs.length > 0 && (
          <Stack spacing={2}>
            {needs.map((need) => (
              <Card key={need.id} variant="outlined" sx={{ borderRadius: 2 }}>
                <CardContent sx={{ '&:last-child': { pb: 2 } }}>
                  <Stack
                    direction="row"
                    alignItems="flex-start"
                    justifyContent="space-between"
                    gap={1}
                    sx={{ mb: 1 }}
                  >
                    <Typography variant="subtitle1" fontWeight={700} sx={{ flex: 1 }}>
                      {need.title}
                    </Typography>
                    <Chip
                      label={need.priority}
                      size="small"
                      color={priorityChipColor(need.priority)}
                      sx={{ fontWeight: 600, flexShrink: 0 }}
                    />
                  </Stack>
                  <Chip
                    label={categoryNameById.get(need.category_id) ?? 'Unknown category'}
                    size="small"
                    variant="outlined"
                    sx={{ mb: 1.5 }}
                  />
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 1.5, whiteSpace: 'pre-wrap' }}>
                    {need.description}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    <strong>Needed:</strong> {need.quantity_needed}
                    {' · '}
                    <strong>Pledged:</strong> {need.quantity_pledged}
                    {' · '}
                    <strong>On hand:</strong> {need.current_quantity}
                  </Typography>
                  <Button
                    component={Link}
                    to={`/shelters/${shelterId}/needs/${need.id}`}
                    size="small"
                    sx={{ mt: 1.5, alignSelf: 'flex-start' }}
                  >
                    View details
                  </Button>
                </CardContent>
              </Card>
            ))}
          </Stack>
        )}

        {!loading && !error && total > 0 && (
          <Stack
            direction={{ xs: 'column', sm: 'row' }}
            alignItems="center"
            justifyContent="space-between"
            spacing={2}
            sx={{ mt: 3 }}
          >
            <Typography variant="body2" color="text.secondary">
              Page {page} of {totalPages} · {total} total
            </Typography>
            <Stack direction="row" spacing={1}>
              <Button
                variant="outlined"
                size="small"
                disabled={page <= 1}
                onClick={() => updateQuery({ page: String(page - 1) })}
              >
                Previous
              </Button>
              <Button
                variant="outlined"
                size="small"
                disabled={page >= totalPages}
                onClick={() => updateQuery({ page: String(page + 1) })}
              >
                Next
              </Button>
            </Stack>
          </Stack>
        )}
      </Paper>
    </Box>
  );
}
