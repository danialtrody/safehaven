import {
  Modal,
  Box,
  Typography,
  Chip,
  Divider,
  IconButton,
  Stack,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import LocationOnIcon from '@mui/icons-material/LocationOn';
import PhoneIcon from '@mui/icons-material/Phone';
import AccessTimeIcon from '@mui/icons-material/AccessTime';
import PeopleIcon from '@mui/icons-material/People';
import PetsIcon from '@mui/icons-material/Pets';
import AccessibleIcon from '@mui/icons-material/Accessible';
import HomeIcon from '@mui/icons-material/Home';
import type { ShelterResponse } from '../types';

interface Props {
  shelter: ShelterResponse | null;
  onClose: () => void;
}

export default function ShelterModal({ shelter, onClose }: Props) {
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
          width: { xs: '90%', sm: 480 },
          bgcolor: 'background.paper',
          borderRadius: 4,
          boxShadow: 24,
          overflow: 'hidden',
          outline: 'none',
        }}
      >
        {/* Header */}
        <Box
          sx={{
            bgcolor: isOpen ? '#e8f5e9' : '#fdecea',
            px: 3,
            py: 2.5,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1.5 }}>
            <HomeIcon sx={{ fontSize: 36, color: isOpen ? 'success.main' : 'error.light' }} />
            <Box>
              <Typography variant="h6" fontWeight={700} lineHeight={1.2}>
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
          <IconButton onClick={onClose} size="small">
            <CloseIcon />
          </IconButton>
        </Box>

        {/* Body */}
        <Box sx={{ px: 3, py: 2.5 }}>
          <Stack spacing={2}>

            {/* Address */}
            <Box sx={{ display: 'flex', gap: 1.5, alignItems: 'flex-start' }}>
              <LocationOnIcon sx={{ color: 'text.secondary', mt: 0.2 }} />
              <Box>
                <Typography variant="body2" color="text.secondary" fontWeight={600}>
                  Address
                </Typography>
                <Typography variant="body1">
                  {shelter.address.street}, {shelter.address.city}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  ZIP: {shelter.address.zip_code}
                </Typography>
              </Box>
            </Box>

            <Divider />

            {/* Phone */}
            <Box sx={{ display: 'flex', gap: 1.5, alignItems: 'center' }}>
              <PhoneIcon sx={{ color: 'text.secondary' }} />
              <Box>
                <Typography variant="body2" color="text.secondary" fontWeight={600}>
                  Contact
                </Typography>
                <Typography variant="body1">{shelter.contact_phone}</Typography>
              </Box>
            </Box>

            <Divider />

            {/* Opening Hours */}
            <Box sx={{ display: 'flex', gap: 1.5, alignItems: 'center' }}>
              <AccessTimeIcon sx={{ color: 'text.secondary' }} />
              <Box>
                <Typography variant="body2" color="text.secondary" fontWeight={600}>
                  Opening Hours
                </Typography>
                <Typography variant="body1">{shelter.opening_hours}</Typography>
              </Box>
            </Box>

            <Divider />

            {/* Capacity */}
            <Box sx={{ display: 'flex', gap: 1.5, alignItems: 'center' }}>
              <PeopleIcon sx={{ color: 'text.secondary' }} />
              <Box>
                <Typography variant="body2" color="text.secondary" fontWeight={600}>
                  Capacity
                </Typography>
                <Typography variant="body1">{shelter.max_capacity} people</Typography>
              </Box>
            </Box>

            <Divider />

            {/* Features */}
            <Box>
              <Typography variant="body2" color="text.secondary" fontWeight={600} sx={{ mb: 1 }}>
                Features
              </Typography>
              <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                {shelter.is_wheelchair_accessible ? (
                  <Chip icon={<AccessibleIcon />} label="Wheelchair Accessible" color="primary" variant="outlined" />
                ) : (
                  <Chip icon={<AccessibleIcon />} label="Not Accessible" variant="outlined" color="default" />
                )}
                {shelter.pet_friendly ? (
                  <Chip icon={<PetsIcon />} label="Pet Friendly" color="primary" variant="outlined" />
                ) : (
                  <Chip icon={<PetsIcon />} label="No Pets" variant="outlined" color="default" />
                )}
              </Box>
            </Box>

          </Stack>
        </Box>
      </Box>
    </Modal>
  );
}
