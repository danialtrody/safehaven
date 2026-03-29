import { Modal, Box, Typography, Chip, IconButton, Button } from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import HomeIcon from '@mui/icons-material/Home';
import type { ShelterResponse } from '../types';
import ShelterInfo from './ShelterInfo';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

interface Props {
  shelter: ShelterResponse | null;
  onClose: () => void;
}

export default function ShelterModal({ shelter, onClose }: Props) {
  const navigate = useNavigate();
  const { user } = useAuth();

  if (!shelter) return null;

  const isOpen = shelter.status === 'OPEN';

  return (
    <Modal open={!!shelter} onClose={onClose}>
      <Box
        sx={{
          position: 'absolute',
          top: '50%',
          left: '50%',
          transform: 'translate(-50%, -50%)',
          width: { xs: '95%', sm: '90%', md: 480 },
          maxHeight: { xs: '90vh', md: '85vh' },
          bgcolor: 'background.paper',
          borderRadius: { xs: 2, md: 4 },
          boxShadow: 24,
          overflow: 'auto',
          outline: 'none',
        }}
      >
        {/* Header */}
        <Box
          sx={{
            bgcolor: isOpen ? '#e8f5e9' : '#fdecea',
            px: { xs: 2, md: 3 },
            py: { xs: 2, md: 2.5 },
            display: 'flex',
            alignItems: 'flex-start',
            justifyContent: 'space-between',
            gap: 1,
            position: 'sticky',
            top: 0,
            zIndex: 1,
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: { xs: 1, md: 1.5 }, minWidth: 0 }}>
            <HomeIcon
              sx={{
                fontSize: { xs: 28, md: 36 },
                color: isOpen ? 'success.main' : 'error.light',
                flexShrink: 0,
              }}
            />
            <Box sx={{ minWidth: 0 }}>
              <Typography
                variant="h6"
                fontWeight={700}
                lineHeight={1.2}
                sx={{
                  fontSize: { xs: '1rem', md: '1.25rem' },
                  wordBreak: 'break-word',
                }}
              >
                {shelter.name}
              </Typography>
              <Chip
                label={shelter.status}
                size="small"
                color={isOpen ? 'success' : 'error'}
                sx={{ fontWeight: 600, mt: 0.5 }}
              />
            </Box>
          </Box>
          <IconButton onClick={onClose} size="small" sx={{ flexShrink: 0 }}>
            <CloseIcon />
          </IconButton>
        </Box>

        {/* Content */}
        <Box sx={{ px: { xs: 2, md: 3 }, py: { xs: 2, md: 2.5 } }}>
          <ShelterInfo shelter={shelter} />

          {user?.role === 'CITIZEN' && (
            <Button
              variant="outlined"
              color="primary"
              size="small"
              fullWidth
              sx={{ mt: 2, fontSize: '0.75rem', textTransform: 'none', py: 0.5, minHeight: 28 }}
              onClick={() => {
                onClose();
                navigate(`/shelters/${shelter.id}/needs`);
              }}
            >
              View Needs
            </Button>
          )}
        </Box>
      </Box>
    </Modal>
  );
}