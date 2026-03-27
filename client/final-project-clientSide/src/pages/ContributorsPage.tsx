import { Box, Button, Typography, CircularProgress, Alert } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useNavigate } from 'react-router-dom';
import { useContributors } from '../hooks/useContributors';
import ContributorCard from '../components/ContributorCard';

export default function ContributorsPage() {
  const navigate = useNavigate();
  const { contributors, loading, error, toggleBlock } = useContributors();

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
        Shelter Users
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        {contributors.length} user{contributors.length !== 1 ? 's' : ''} have pledged to your shelter
      </Typography>

      {contributors.length === 0 ? (
        <Alert severity="info">No users have pledged to your shelter yet.</Alert>
      ) : (
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1.5 }}>
          {contributors.map((contributor) => (
            <ContributorCard
              key={contributor.id}
              contributor={contributor}
              onToggleBlock={toggleBlock}
            />
          ))}
        </Box>
      )}
    </Box>
  );
}
