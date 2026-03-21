import { Box } from '@mui/material';
import LoginForm from '../components/forms/LoginForm';

export default function LoginPage() {
  return (
    <Box sx={{ minHeight: 'calc(100vh - 64px)', bgcolor: '#f0f2f5' }}>
      <LoginForm />
    </Box>
  );
}
