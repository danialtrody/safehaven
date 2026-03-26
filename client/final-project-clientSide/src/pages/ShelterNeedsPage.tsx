import { Navigate, useNavigate, useParams } from 'react-router-dom';
import { Box, Button } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import ShelterNeedsList from '../components/ShelterNeedsList';

export default function ShelterNeedsPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();

  if (!id) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <Box>
      <Box sx={{ maxWidth: 720, mx: 'auto', px: 2, pt: 2 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => navigate(-1)}
          sx={{ mb: 1 }}
        >
          Back
        </Button>
      </Box>
      <ShelterNeedsList shelterId={id} />
    </Box>
  );
}
