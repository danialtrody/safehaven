import { Navigate, useNavigate, useParams } from 'react-router-dom';
import { Box, Button } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import CreateNeedForm from '../components/forms/CreateNeedForm';
import { useAuth } from '../context/AuthContext';

export default function CreateNeedPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();

  if (!id) {
    return <Navigate to="/dashboard" replace />;
  }

  if (
    user?.shelter_id &&
    String(user.shelter_id).trim().toLowerCase() !== String(id).trim().toLowerCase()
  ) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <Box>
      <Box sx={{ maxWidth: 560, mx: 'auto', px: 2, pt: 2 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => navigate(`/shelters/${id}`)}
          sx={{ mb: 1 }}
        >
          Back to shelter
        </Button>
      </Box>
      <CreateNeedForm shelterId={id} />
    </Box>
  );
}
