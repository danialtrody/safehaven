import {
  Box,
  Typography,
  Container,
  Alert,
  Button,
  CircularProgress,
  InputAdornment,
  TextField,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import RefreshIcon from '@mui/icons-material/Refresh';
import HomeWorkIcon from '@mui/icons-material/HomeWork';
import { useState } from 'react';
import { useShelters } from '../hooks/useShelters';
import SheltersList from '../components/SheltersList';

export default function HomePage() {
  const { shelters, loading, error, refetch } = useShelters();
  const [search, setSearch] = useState('');

  const filtered = shelters.filter((s) =>
    s.name.toLowerCase().includes(search.toLowerCase()) ||
    (s.address?.city ?? '').toLowerCase().includes(search.toLowerCase())
  );

  return (
    <Box>
      {/* Hero */}
      <Box
        sx={{
          bgcolor: 'primary.main',
          color: 'white',
          py: { xs: 6, md: 10 },
          px: 2,
          textAlign: 'center',
        }}
      >
        <Box sx={{ display: 'flex', justifyContent: 'center', mb: 2 }}>
          <HomeWorkIcon sx={{ fontSize: 56 }} />
        </Box>
        <Typography variant="h3" fontWeight={800} gutterBottom>
          Find a Shelter Near You
        </Typography>
        <Typography variant="h6" sx={{ opacity: 0.85, mb: 4 }}>
          Browse available shelters, check their status, and find the right place for you.
        </Typography>

        <Box sx={{ maxWidth: 480, mx: 'auto' }}>
          <TextField
            fullWidth
            placeholder="Search by name or city…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            InputProps={{
              startAdornment: (
                <InputAdornment position="start">
                  <SearchIcon sx={{ color: 'white' }} />
                </InputAdornment>
              ),
              sx: {
                bgcolor: 'rgba(255,255,255,0.15)',
                borderRadius: 2,
                color: 'white',
                '& fieldset': { border: 'none' },
                '& input': { color: 'white' },
                '& input::placeholder': { color: 'rgba(255,255,255,0.7)' },
              },
            }}
          />
        </Box>
      </Box>

      {/* Shelters list */}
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
            <Typography variant="h6" fontWeight={700} mb={1}>
              {filtered.length === 0
                ? 'No shelters found'
                : `${filtered.length} shelter${filtered.length !== 1 ? 's' : ''} available`}
            </Typography>
            <SheltersList shelters={filtered} />
          </>
        )}
      </Container>
    </Box>
  );
}
