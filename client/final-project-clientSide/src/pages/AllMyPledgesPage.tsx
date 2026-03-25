import { Box, Typography, CircularProgress, Alert, Divider, TextField, InputAdornment, Button } from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAllMyPledges } from '../hooks/usePledges';
import { useDebounce } from '../hooks/useDebounce';
import PledgesList from '../components/PledgesList';

export default function AllMyPledgesPage() {
  const { data, loading, error } = useAllMyPledges();
  const [search, setSearch] = useState('');
  const debouncedSearch = useDebounce(search, 500);
  const navigate = useNavigate();

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ maxWidth: 600, mx: 'auto', py: 6, px: 2 }}>
        <Alert severity="error">{error.message}</Alert>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 600, mx: 'auto', py: 2, px: 2 }}>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate('/')} sx={{ mb: 1 }}>
        Back to Home
      </Button>

      <Typography variant="h5" fontWeight={800} gutterBottom>
        My Pledges
      </Typography>

      {data.length > 0 && (
        <TextField
          fullWidth
          size="small"
          placeholder="Search by shelter name..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          sx={{ mb: 3 }}
          slotProps={{
            input: {
              startAdornment: (
                <InputAdornment position="start">
                  <SearchIcon fontSize="small" />
                </InputAdornment>
              ),
            },
          }}
        />
      )}

      {data.length === 0 ? (
        <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
          You have no pledges yet.
        </Typography>
      ) : (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
          {data
            .filter(({ shelter }) => shelter.name.toLowerCase().includes(debouncedSearch.toLowerCase()))
            .map(({ shelter, pledges, needs }) => (
            <Box key={shelter.id}>
              <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 1 }}>
                {shelter.name}
              </Typography>
              <PledgesList pledges={pledges} loading={false} error={null} needs={needs} />
              <Divider sx={{ mt: 2 }} />
            </Box>
          ))}
        </Box>
      )}
    </Box>
  );
}
