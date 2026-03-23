import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Box, Button, TextField, Typography, Paper,
  InputAdornment, IconButton, MenuItem, Alert, CircularProgress,
  Divider, FormControlLabel, Checkbox,
} from '@mui/material';
import { Visibility, VisibilityOff, PersonAddOutlined, HomeWork } from '@mui/icons-material';
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { registerSchema, type RegisterFormData } from '../../schemas/auth.schema';
import { authApi } from '../../api/auth';

export default function RegisterForm() {
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const {
    register,
    handleSubmit,
    watch,
    control,
    formState: { errors },
  } = useForm<RegisterFormData>({
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    resolver: zodResolver(registerSchema) as any,
    defaultValues: { role: 'CITIZEN' },
  });

  const role = watch('role');
  const isManager = role === 'MANAGER';

  const onSubmit = async (data: RegisterFormData) => {
    setLoading(true);
    setError(null);
    try {
      await authApi.register({
        full_name: data.full_name,
        phone_number: data.phone_number,
        password: data.password,
        role: data.role,
        ...(data.role === 'MANAGER' && data.shelter ? { shelter: data.shelter } : {}),
      });

      navigate('/login');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
      <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 480, borderRadius: 2 }}>

        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
          <Box sx={{ bgcolor: 'success.main', borderRadius: '50%', p: 1.5, mb: 1, display: 'flex' }}>
            <PersonAddOutlined sx={{ color: 'white' }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>Create Account</Typography>
        </Box>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        <Box component="form" onSubmit={handleSubmit(onSubmit)} sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>

          <TextField select label="Role" fullWidth defaultValue="CITIZEN" {...register('role')}>
            <MenuItem value="CITIZEN">Citizen</MenuItem>
            <MenuItem value="MANAGER">Manager</MenuItem>
          </TextField>

          <TextField
            label="Full Name"
            {...register('full_name')}
            error={!!errors.full_name}
            helperText={errors.full_name?.message}
            fullWidth
          />
          <TextField
            label="Phone Number"
            placeholder="0501234567"
            {...register('phone_number')}
            error={!!errors.phone_number}
            helperText={errors.phone_number?.message}
            fullWidth
          />
          <TextField
            label="Password"
            type={showPassword ? 'text' : 'password'}
            {...register('password')}
            error={!!errors.password}
            helperText={errors.password?.message}
            fullWidth
            slotProps={{
              input: {
                endAdornment: (
                  <InputAdornment position="end">
                    <IconButton onClick={() => setShowPassword((p) => !p)} edge="end">
                      {showPassword ? <VisibilityOff /> : <Visibility />}
                    </IconButton>
                  </InputAdornment>
                ),
              },
            }}
          />
          <TextField
            label="Confirm Password"
            type="password"
            {...register('confirm')}
            error={!!errors.confirm}
            helperText={errors.confirm?.message}
            fullWidth
          />

          {isManager && (
            <>
              <Divider sx={{ mt: 1 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <HomeWork fontSize="small" color="warning" />
                  <Typography variant="caption" color="text.secondary" fontWeight={600}>
                    Shelter Details
                  </Typography>
                </Box>
              </Divider>

              <TextField
                label="Shelter Name"
                {...register('shelter.name')}
                error={!!errors.shelter?.name}
                helperText={errors.shelter?.name?.message}
                fullWidth
              />

              <TextField
                label="Street"
                {...register('shelter.address.street')}
                error={!!errors.shelter?.address?.street}
                helperText={errors.shelter?.address?.street?.message}
                fullWidth
              />
              <Box sx={{ display: 'flex', gap: 2 }}>
                <TextField
                  label="City"
                  {...register('shelter.address.city')}
                  error={!!errors.shelter?.address?.city}
                  helperText={errors.shelter?.address?.city?.message}
                  fullWidth
                />
                <TextField
                  label="Zip Code"
                  {...register('shelter.address.zip_code')}
                  error={!!errors.shelter?.address?.zip_code}
                  helperText={errors.shelter?.address?.zip_code?.message}
                  fullWidth
                />
              </Box>

              <Box sx={{ display: 'flex', gap: 2 }}>
                <TextField
                  label="Latitude"
                  {...register('shelter.latitude')}
                  error={!!errors.shelter?.latitude}
                  helperText={errors.shelter?.latitude?.message}
                  fullWidth
                />
                <TextField
                  label="Longitude"
                  {...register('shelter.longitude')}
                  error={!!errors.shelter?.longitude}
                  helperText={errors.shelter?.longitude?.message}
                  fullWidth
                />
              </Box>

              <Box sx={{ display: 'flex', gap: 2 }}>
                <TextField
                  label="Max Capacity"
                  type="number"
                  {...register('shelter.max_capacity')}
                  error={!!errors.shelter?.max_capacity}
                  helperText={errors.shelter?.max_capacity?.message}
                  fullWidth
                />
                <TextField
                  select
                  label="Status"
                  defaultValue=""
                  {...register('shelter.status')}
                  error={!!errors.shelter?.status}
                  helperText={errors.shelter?.status?.message}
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
                {...register('shelter.contact_phone')}
                error={!!errors.shelter?.contact_phone}
                helperText={errors.shelter?.contact_phone?.message}
                fullWidth
              />

              <TextField
                label="Opening Hours"
                placeholder="e.g. 08:00 - 20:00"
                {...register('shelter.opening_hours')}
                error={!!errors.shelter?.opening_hours}
                helperText={errors.shelter?.opening_hours?.message}
                fullWidth
              />

              <Box sx={{ display: 'flex', gap: 3 }}>
                <Controller
                  name="shelter.is_wheelchair_accessible"
                  control={control}
                  defaultValue={false}
                  render={({ field }) => (
                    <FormControlLabel
                      control={<Checkbox {...field} checked={!!field.value} />}
                      label="Wheelchair Accessible"
                    />
                  )}
                />
                <Controller
                  name="shelter.pet_friendly"
                  control={control}
                  defaultValue={false}
                  render={({ field }) => (
                    <FormControlLabel
                      control={<Checkbox {...field} checked={!!field.value} />}
                      label="Pet Friendly"
                    />
                  )}
                />
              </Box>
            </>
          )}

          <Button
            type="submit"
            variant="contained"
            color="success"
            size="large"
            fullWidth
            sx={{ mt: 1 }}
            disabled={loading}
            startIcon={loading ? <CircularProgress size={18} color="inherit" /> : null}
          >
            {loading ? 'Registering…' : 'Register'}
          </Button>
        </Box>

      </Paper>
    </Box>
  );
}
