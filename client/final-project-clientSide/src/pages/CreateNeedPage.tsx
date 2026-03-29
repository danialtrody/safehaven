import { Navigate, useParams } from 'react-router-dom';
import { Box } from '@mui/material';
import CreateNeedForm from '../components/forms/CreateNeedForm';
import { useAuth } from '../context/AuthContext';

export default function CreateNeedPage() {
  const { id } = useParams<{ id: string }>();
  const { user } = useAuth();

  if (!id) {
    return <Navigate to="/dashboard" replace />;
  }

  if (
    user?.shelter_id &&
    String(user.shelter_id) !== String(id)
  ) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <Box>
      <CreateNeedForm shelterId={id} />
    </Box>
  );
}
