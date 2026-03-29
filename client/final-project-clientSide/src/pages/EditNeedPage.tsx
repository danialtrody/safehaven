import { Navigate, useNavigate, useParams } from 'react-router-dom';
import { Box, Button } from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import EditNeedForm from '../components/forms/EditNeedForm';
import { useAuth } from '../context/AuthContext';

export default function EditNeedPage() {
  const { id, needId } = useParams<{ id: string; needId: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();

  if (!id || !needId) {
    return <Navigate to="/dashboard" replace />;
  }

  if (user?.shelter_id && String(user.shelter_id) !== String(id)) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <Box>
      <Box sx={{ maxWidth: 560, mx: 'auto', px: 2, pt: 2 }}>
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={() => navigate(`/shelters/${id}/needs/${needId}`)}
          sx={{ mb: 1 }}
        >
          Back to need details
        </Button>
      </Box>
      <EditNeedForm
        shelterId={id}
        needId={needId}
        onSuccess={() => navigate(`/shelters/${id}/needs/${needId}`)}
        onDeleted={() => navigate(`/shelters/${id}/needs`)}
      />
    </Box>
  );
}
