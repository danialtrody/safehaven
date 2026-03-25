import { Box, Typography, Chip, CircularProgress, Alert, Button, Paper } from '@mui/material';
import { useNavigate, useParams } from 'react-router-dom';
import { useShelter } from '../hooks/useShelter';
import { useAuth } from '../context/AuthContext';
import HomeIcon from '@mui/icons-material/Home';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import ShelterInfo from '../components/ShelterInfo';


export default function ShelterDetailPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { shelter, loading, error } = useShelter(id);
  const { user } = useAuth();


  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !shelter) {
    return (
      <Box sx={{ maxWidth: 600, mx: "auto", py: 6, px: 2 }}>
        <Alert severity="error">{error?.message ?? "Shelter not found"}</Alert>
        <Button
          startIcon={<ArrowBackIcon />}
          sx={{ mt: 2 }}
          onClick={() => navigate(-1)}
        >
          Go Back
        </Button>
      </Box>
    );
  }

  const isOpen = shelter.status === "OPEN";


  const handleEdit = () => {
    return navigate(`/shelters/${shelter.id}/edit`);
  };

  return (
    <Box sx={{ maxWidth: 700, mx: "auto", py: 2, px: 2 }}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate(-1)}
        sx={{ mb: 1 }}
      >
        Back to Dashboard
      </Button>

      <Paper elevation={3} sx={{ borderRadius: 4, overflow: "hidden" }}>
        <Box
          sx={{
            bgcolor: isOpen ? "#e8f5e9" : "#fdecea",
            px: 3,
            py: 2,
            display: "flex",
            alignItems: "center",
            gap: 2,
          }}
        >
          <Box
            sx={{
              bgcolor: "white",
              borderRadius: "50%",
              p: 1.5,
              display: "flex",
              boxShadow: 2,
            }}
          >
            <HomeIcon
              sx={{
                fontSize: 36,
                color: isOpen ? "success.main" : "error.light",
              }}
            />
          </Box>
          <Box>
            <Typography variant="h5" fontWeight={800} lineHeight={1.2}>
              {shelter.name}
            </Typography>
            <Chip
              label={shelter.status}
              color={isOpen ? "success" : "error"}
              sx={{ fontWeight: 700, mt: 0.5 }}
            />
          </Box>
        </Box>

        <Box sx={{ px: 3, py: 2 }}>
          <ShelterInfo shelter={shelter} />
          <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
            <Button variant="contained" color="primary" onClick={handleEdit}>
              Edit Shelter
            </Button>
            {user?.shelter_id && (
              <Button
                variant="outlined"
                color="secondary"
                onClick={() => navigate(`/manager/shelters/${user.shelter_id}/pledges`)}
              >
                Manage Pledges
              </Button>
            )}
          </Box>
        </Box>
      </Paper>
    </Box>
  );
}
