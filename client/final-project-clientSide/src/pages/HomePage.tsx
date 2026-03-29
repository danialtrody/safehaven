import {
  Box,
  Typography,
  Container,
  Alert,
  Button,
  CircularProgress,
  InputAdornment,
  TextField,
  ToggleButton,
  ToggleButtonGroup,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import RefreshIcon from '@mui/icons-material/Refresh';
import HomeWorkIcon from '@mui/icons-material/HomeWork';
import ViewListIcon from '@mui/icons-material/ViewList';
import MapIcon from '@mui/icons-material/Map';
import { useState } from 'react';
import { useShelters } from '../hooks/useShelters';
import SheltersList from '../components/SheltersList';
import SheltersMap from '../components/SheltersMap';

type ViewMode = 'list' | 'map';

export default function HomePage() {
  const { shelters, loading, error, refetch } = useShelters();
  const [search, setSearch] = useState('');
  const [viewMode, setViewMode] = useState<ViewMode>('list');

  const filtered = shelters.filter((s) =>
    s.name.toLowerCase().includes(search.toLowerCase()) ||
    (s.address?.city ?? '').toLowerCase().includes(search.toLowerCase())
  );

  return (
    <Box>
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: { xs: 2, md: 3 },
          px: 2,
          textAlign: 'center',
        }}
      >
        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 1, mb: 0.5 }}>
          <HomeWorkIcon sx={{ fontSize: 28 }} />
          <Typography variant="h6" fontWeight={800}>
            Find a Shelter Near You
          </Typography>
        </Box>
        <Typography variant="body2" sx={{ opacity: 0.85, mb: 2 }}>
          Browse available shelters, check their status, and find the right place for you.
        </Typography>

        <Box sx={{ maxWidth: 320, mx: 'auto' }}>
          <TextField
            fullWidth
            size="small"
            placeholder="Search by name or city…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            slotProps={{
              input: {
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon sx={{ color: 'white', fontSize: 18 }} />
                  </InputAdornment>
                ),
                sx: {
                  bgcolor: 'rgba(255,255,255,0.15)',
                  borderRadius: 2,
                  color: 'white',
                  '& fieldset': { border: 'none' },
                  '& input': { color: 'white', fontSize: '0.875rem' },
                  '& input::placeholder': { color: 'rgba(255,255,255,0.7)' },
                },
              },
            }}
          />
        </Box>
      </Box>

      <Container maxWidth="lg" sx={{ py: 5 }}>
        {loading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress size={48} />
          </Box>
        )}

        {error && (
          <Box sx={{ maxWidth: 480, mx: 'auto' }}>
            <Alert severity="error" sx={{ mb: 2 }}>
              {error.message}
            </Alert>
            <Button
              variant="contained"
              fullWidth
              startIcon={<RefreshIcon />}
              onClick={() => refetch()}
            >
              Try Again
            </Button>
          </Box>
        )}

        {!loading && !error && (
          <>
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: 1,
                mb: 2,
              }}
            >
              <Typography variant="h6" fontWeight={700}>
                {filtered.length === 0
                  ? 'No shelters found'
                  : `${filtered.length} shelter${filtered.length !== 1 ? 's' : ''} available`}
              </Typography>

              <ToggleButtonGroup
                value={viewMode}
                exclusive
                onChange={(_, val) => val && setViewMode(val)}
                size="small"
              >
                <ToggleButton value="list" aria-label="list view">
                  <ViewListIcon sx={{ mr: 0.5 }} fontSize="small" />
                  List
                </ToggleButton>
                <ToggleButton value="map" aria-label="map view">
                  <MapIcon sx={{ mr: 0.5 }} fontSize="small" />
                  Map
                </ToggleButton>
              </ToggleButtonGroup>
            </Box>

            {viewMode === 'list' ? (
              <SheltersList shelters={filtered} />
            ) : (
              <SheltersMap shelters={filtered} />
            )}
          </>
        )}
      </Container>
    </Box>
  );
}
