import { Box, Typography, Divider, Chip, Stack } from '@mui/material';
import LocationOnIcon from '@mui/icons-material/LocationOn';
import PhoneIcon from '@mui/icons-material/Phone';
import AccessTimeIcon from '@mui/icons-material/AccessTime';
import PeopleIcon from '@mui/icons-material/People';
import PetsIcon from '@mui/icons-material/Pets';
import AccessibleIcon from '@mui/icons-material/Accessible';
import type { ShelterResponse } from '../types';

interface Props {
  shelter: ShelterResponse;
}

export default function ShelterInfo({ shelter }: Props) {
  return (
    <Stack spacing={1.5}>
      <Box sx={{ display: 'flex', gap: 2, alignItems: 'flex-start' }}>
        <LocationOnIcon sx={{ color: 'text.secondary', mt: 0.3, flexShrink: 0 }} />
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

      <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
        <PhoneIcon sx={{ color: 'text.secondary', flexShrink: 0 }} />
        <Box>
          <Typography variant="body2" color="text.secondary" fontWeight={600}>
            Contact Phone
          </Typography>
          <Typography variant="body1">{shelter.contact_phone}</Typography>
        </Box>
      </Box>

      <Divider />

      <Box sx={{ display: 'flex', gap: 2, alignItems: 'flex-start' }}>
        <AccessTimeIcon sx={{ color: 'text.secondary', mt: 0.3, flexShrink: 0 }} />
        <Box>
          <Typography variant="body2" color="text.secondary" fontWeight={600}>
            Opening Hours
          </Typography>
          <Typography variant="body1">{shelter.opening_hours}</Typography>
        </Box>
      </Box>

      <Divider />

      <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
        <PeopleIcon sx={{ color: 'text.secondary', flexShrink: 0 }} />
        <Box>
          <Typography variant="body2" color="text.secondary" fontWeight={600}>
            Capacity
          </Typography>
          <Typography variant="body1">{shelter.max_capacity} people</Typography>
        </Box>
      </Box>

      <Divider />

      <Box>
        <Typography variant="body2" color="text.secondary" fontWeight={600} sx={{ mb: 1 }}>
          Features
        </Typography>
        <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap', alignItems: 'center' }}>
          <Chip
            size="small"
            icon={<AccessibleIcon sx={{ fontSize: 14 }} />}
            label={shelter.is_wheelchair_accessible ? 'Wheelchair Accessible' : 'Not Accessible'}
            color={shelter.is_wheelchair_accessible ? 'primary' : 'default'}
            variant="outlined"
            sx={{
              height: 20,
              fontSize: '0.65rem',
              '& .MuiChip-icon': { ml: '4px' },
              '& .MuiChip-label': { px: 0.5, py: 0 },
            }}
          />
          <Chip
            size="small"
            icon={<PetsIcon sx={{ fontSize: 14 }} />}
            label={shelter.pet_friendly ? 'Pet Friendly' : 'No Pets Allowed'}
            color={shelter.pet_friendly ? 'primary' : 'default'}
            variant="outlined"
            sx={{
              height: 20,
              fontSize: '0.65rem',
              '& .MuiChip-icon': { ml: '4px' },
              '& .MuiChip-label': { px: 0.5, py: 0 },
            }}
          />
        </Box>
      </Box>
    </Stack>
  );
}
