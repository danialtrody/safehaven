import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Box, Button, TextField, Typography, Paper, MenuItem,
  FormControlLabel, Checkbox, Alert, CircularProgress, Divider,
} from '@mui/material';
import { HomeWork } from '@mui/icons-material';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { shelterSchema, type ShelterFormData } from '../../schemas/shelter.schema';
import { shelterApi } from '../../api/shelter';

export default function ShelterForm() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const { register, handleSubmit, control, formState: { errors } } = useForm<ShelterFormData>({
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    resolver: zodResolver(shelterSchema) as any,
    defaultValues: {
      is_wheelchair_accessible: false,
      pet_friendly: false,
    },
  });

  const onSubmit = async (data: ShelterFormData) => {
    setLoading(true);
    setError(null);
    try {
      await shelterApi.create({ ...data });
      navigate('/login');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create shelter');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
      <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 560, borderRadius: 2 }}>

        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
          <Box sx={{ bgcolor: 'warning.main', borderRadius: '50%', p: 1.5, mb: 1, display: 'flex' }}>
            <HomeWork sx={{ color: 'white' }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>Create Your Shelter</Typography>
          <Typography variant="body2" color="text.secondary" mt={0.5}>
            Fill in the details for your shelter registration
          </Typography>
        </Box>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        <Box component="form" onSubmit={handleSubmit(onSubmit)} sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>

          <TextField
            label="Shelter Name"
            {...register('name')}
            error={!!errors.name}
            helperText={errors.name?.message}
            fullWidth
          />

          <Divider><Typography variant="caption" color="text.secondary">Address</Typography></Divider>

          <TextField
            label="Street"
            {...register('address.street')}
            error={!!errors.address?.street}
            helperText={errors.address?.street?.message}
            fullWidth
          />
          <Box sx={{ display: 'flex', gap: 2 }}>
            <TextField
              label="City"
              {...register('address.city')}
              error={!!errors.address?.city}
              helperText={errors.address?.city?.message}
              fullWidth
            />
            <TextField
              label="Zip Code"
              {...register('address.zip_code')}
              error={!!errors.address?.zip_code}
              helperText={errors.address?.zip_code?.message}
              fullWidth
            />
          </Box>

          <Divider><Typography variant="caption" color="text.secondary">Location</Typography></Divider>

          <Box sx={{ display: 'flex', gap: 2 }}>
            <TextField
              label="Latitude"
              {...register('latitude')}
              error={!!errors.latitude}
              helperText={errors.latitude?.message}
              fullWidth
            />
            <TextField
              label="Longitude"
              {...register('longitude')}
              error={!!errors.longitude}
              helperText={errors.longitude?.message}
              fullWidth
            />
          </Box>

          <Divider><Typography variant="caption" color="text.secondary">Details</Typography></Divider>

          <Box sx={{ display: 'flex', gap: 2 }}>
            <TextField
              label="Max Capacity"
              type="number"
              {...register('max_capacity')}
              error={!!errors.max_capacity}
              helperText={errors.max_capacity?.message}
              fullWidth
            />
            <TextField
              select
              label="Status"
              defaultValue=""
              {...register('status')}
              error={!!errors.status}
              helperText={errors.status?.message}
              fullWidth
            >
              <MenuItem value="OPEN">Open</MenuItem>
              <MenuItem value="CLOSED">Closed</MenuItem>
              <MenuItem value="FULL">Full</MenuItem>
            </TextField>
          </Box>

          <TextField
            label="Contact Phone"
            placeholder="0501234567"
            {...register('contact_phone')}
            error={!!errors.contact_phone}
            helperText={errors.contact_phone?.message}
            fullWidth
          />

          <TextField
            label="Opening Hours"
            placeholder="e.g. 08:00 - 20:00"
            {...register('opening_hours')}
            error={!!errors.opening_hours}
            helperText={errors.opening_hours?.message}
            fullWidth
          />

          <Box sx={{ display: 'flex', gap: 3 }}>
            <Controller
              name="is_wheelchair_accessible"
              control={control}
              render={({ field }) => (
                <FormControlLabel
                  control={<Checkbox {...field} checked={field.value} />}
                  label="Wheelchair Accessible"
                />
              )}
            />
            <Controller
              name="pet_friendly"
              control={control}
              render={({ field }) => (
                <FormControlLabel
                  control={<Checkbox {...field} checked={field.value} />}
                  label="Pet Friendly"
                />
              )}
            />
          </Box>

          <Button
            type="submit"
            variant="contained"
            color="warning"
            size="large"
            fullWidth
            sx={{ mt: 1 }}
            disabled={loading}
            startIcon={loading ? <CircularProgress size={18} color="inherit" /> : null}
          >
            {loading ? 'Creating Shelter…' : 'Create Shelter'}
          </Button>

        </Box>
      </Paper>
    </Box>
  );
}
