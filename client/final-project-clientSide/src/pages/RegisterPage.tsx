import { Box } from '@mui/material';
import RegisterForm from '../components/forms/RegisterForm'

export default function RegisterPage() {
  return (
    <Box sx={{ minHeight: 'calc(100vh - 64px)', bgcolor: '#f0f2f5' }}>
      <RegisterForm />
    </Box>
  );
}
