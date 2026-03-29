import { useForm, Controller, type SubmitHandler } from 'react-hook-form';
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
import LocationPickerMap from '../LocationPickerMap';
import {
  OPENING_TIME_OPTIONS,
  formatOpeningHoursString,
  minutesSinceMidnight,
} from '../../utils/openingHours';

const TIME_SELECT_MENU_PROPS = {
  MenuProps: {
    PaperProps: {
      sx: { maxHeight: 200 },
    },
  },
} as const;

export default function RegisterForm() {
  const [showPassword, setShowPassword] = useState(false);
  const [openingHours247, setOpeningHours247] = useState(false);
  const [openTime, setOpenTime] = useState('08:00');
  const [closeTime, setCloseTime] = useState('20:00');
  const [loading, setLoading] = useState(false);
  const [bannerError, setBannerError] = useState<string | null>(null);
  const navigate = useNavigate();

  const {
    register,
    handleSubmit,
    watch,
    control,
    setError,
    clearErrors,
    formState: { errors },
  } = useForm<RegisterFormData>({
   
    resolver: zodResolver(registerSchema) as any,
    defaultValues: { role: 'CITIZEN' },
  });

  const role = watch('role');
  const isManager = role === 'MANAGER';

  const onSubmit: SubmitHandler<RegisterFormData> = async (data) => {
    if (data.role === 'MANAGER' && data.shelter && !openingHours247) {
      if (minutesSinceMidnight(closeTime) <= minutesSinceMidnight(openTime)) {
        setError('shelter.opening_hours', {
          type: 'custom',
          message: 'Closing time must be after opening time',
        });
        return;
      }
    }
    clearErrors('shelter.opening_hours');

    setLoading(true);
    setBannerError(null);
    try {
      const opening_hours =
        data.role === 'MANAGER' && data.shelter
          ? formatOpeningHoursString(openingHours247, openTime, closeTime)
          : undefined;

      await authApi.register({
        full_name: data.full_name,
        phone_number: data.phone_number,
        password: data.password,
        role: data.role,
        ...(data.role === 'MANAGER' && data.shelter
          ? {
              shelter: {
                ...data.shelter,
                ...(opening_hours != null ? { opening_hours } : {}),
              },
            }
          : {}),
      });

      navigate('/login');
    } catch (err) {
      setBannerError(err instanceof Error ? err.message : 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
      <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 480, borderRadius: 2 }}>

        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
          <Box sx={{ bgcolor: 'primary.main', borderRadius: '50%', p: 1.5, mb: 1, display: 'flex' }}>
            <PersonAddOutlined sx={{ color: 'white' }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>Create Account</Typography>
        </Box>

        {bannerError && <Alert severity="error" sx={{ mb: 2 }}>{bannerError}</Alert>}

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

              <Controller
                name="shelter.latitude"
                control={control}
                render={({ field: latField }) => (
                  <Controller
                    name="shelter.longitude"
                    control={control}
                    render={({ field: lngField }) => (
                      <LocationPickerMap
                        value={
                          latField.value != null && lngField.value != null
                            ? { lat: Number(latField.value), lng: Number(lngField.value) }
                            : null
                        }
                        onChange={({ lat, lng }) => {
                          latField.onChange(lat);
                          lngField.onChange(lng);
                        }}
                        error={
                          errors.shelter?.latitude?.message ||
                          errors.shelter?.longitude?.message
                        }
                      />
                    )}
                  />
                )}
              />

              <TextField
                label="Max Capacity"
                type="number"
                {...register('shelter.max_capacity')}
                error={!!errors.shelter?.max_capacity}
                helperText={errors.shelter?.max_capacity?.message}
                fullWidth
              />

              <TextField
                label="Contact Phone"
                placeholder="0501234567"
                {...register('shelter.contact_phone')}
                error={!!errors.shelter?.contact_phone}
                helperText={errors.shelter?.contact_phone?.message}
                fullWidth
              />

              <Box>
                <FormControlLabel
                  control={
                    <Checkbox
                      checked={openingHours247}
                      onChange={(_, checked) => {
                        setOpeningHours247(checked);
                        if (checked) clearErrors('shelter.opening_hours');
                      }}
                    />
                  }
                  label="Open 24/7"
                />
                {!openingHours247 && (
                  <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', mt: 0.5 }}>
                    <TextField
                      select
                      label="Opening time"
                      value={openTime}
                      onChange={(e) => setOpenTime(e.target.value)}
                      fullWidth
                      sx={{ flex: '1 1 140px', minWidth: 140 }}
                      SelectProps={TIME_SELECT_MENU_PROPS}
                    >
                      {OPENING_TIME_OPTIONS.map((t) => (
                        <MenuItem key={t} value={t}>
                          {t}
                        </MenuItem>
                      ))}
                    </TextField>
                    <TextField
                      select
                      label="Closing time"
                      value={closeTime}
                      onChange={(e) => setCloseTime(e.target.value)}
                      fullWidth
                      sx={{ flex: '1 1 140px', minWidth: 140 }}
                      SelectProps={TIME_SELECT_MENU_PROPS}
                    >
                      {OPENING_TIME_OPTIONS.map((t) => (
                        <MenuItem key={t} value={t}>
                          {t}
                        </MenuItem>
                      ))}
                    </TextField>
                  </Box>
                )}
                {errors.shelter?.opening_hours && (
                  <Typography variant="caption" color="error" sx={{ mt: 0.5, display: 'block' }}>
                    {errors.shelter.opening_hours.message}
                  </Typography>
                )}
              </Box>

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
            color="primary"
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
