import { useEffect, useMemo, useState } from 'react';
import { useForm, Controller, type FieldNamesMarkedBoolean } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Box,
  Typography,
  Paper,
  TextField,
  Button,
  Avatar,
  Chip,
  Stack,
  Alert,
  CircularProgress,
  InputAdornment,
  IconButton,
} from '@mui/material';
import { alpha, useTheme } from '@mui/material/styles';
import {
  AutoAwesome,
  Phone,
  PersonOutline,
  LockOutlined,
  Visibility,
  VisibilityOff,
  EventBusyOutlined,
} from '@mui/icons-material';
import { updateProfileSchema, type UpdateProfileFormData } from '../../schemas/auth.schema';
import { userApi } from '../../api/user';
import type { UpdateProfileRequest } from '../../types';
import { useAuth } from '../../context/AuthContext';

function initialsFromName(name: string) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase() ?? '')
    .join('');
}

function buildUpdateProfilePayload(
  data: UpdateProfileFormData,
  dirty: FieldNamesMarkedBoolean<UpdateProfileFormData>,
): UpdateProfileRequest | null {
  const body: UpdateProfileRequest = {};
  if (dirty.full_name) body.full_name = data.full_name;
  if (dirty.phone_number) body.phone_number = data.phone_number;
  if (dirty.new_password && data.new_password && data.new_password.length > 0) {
    body.password = data.new_password;
  }
  return Object.keys(body).length > 0 ? body : null;
}

export default function UpdateProfileForm() {
  const theme = useTheme();
  const { user, updateUser: syncSession } = useAuth();
  const [showPw, setShowPw] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const {
    control,
    handleSubmit,
    reset,
    formState: { errors, dirtyFields, isDirty },
  } = useForm<UpdateProfileFormData>({
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    resolver: zodResolver(updateProfileSchema) as any,
    defaultValues: {
      full_name: user?.full_name ?? '',
      phone_number: user?.phone_number ?? '',
      new_password: '',
      confirm_password: '',
    },
  });

  useEffect(() => {
    if (!user) return;
    reset({
      full_name: user.full_name,
      phone_number: user.phone_number,
      new_password: '',
      confirm_password: '',
    });
  }, [user, reset]);

  const onSubmit = async (data: UpdateProfileFormData) => {
    if (!user) return;
    setSuccess(null);
    setError(null);
    const patch = buildUpdateProfilePayload(data, dirtyFields);
    if (!patch) {
      setSuccess('No changes to save.');
      return;
    }
    setLoading(true);
    try {
      const updated = await userApi.patchSelf(patch);
      syncSession({
        id: String(updated.id),
        full_name: updated.full_name,
        phone_number: updated.phone_number,
      });
      reset({
        full_name: updated.full_name,
        phone_number: updated.phone_number,
        new_password: '',
        confirm_password: '',
      });
      setSuccess('Profile saved — you are all set.');
    } catch (err) {
      setSuccess(null);
      setError(err instanceof Error ? err.message : 'Update failed');
    } finally {
      setLoading(false);
    }
  };

  const heroGradient = useMemo(
    () =>
      `linear-gradient(145deg, ${theme.palette.primary.dark} 0%, ${theme.palette.primary.main} 42%, ${theme.palette.secondary?.main ?? theme.palette.primary.light} 120%)`,
    [theme],
  );

  if (!user) {
    return (
      <Box sx={{ py: 6, textAlign: 'center' }}>
        <Typography color="text.secondary">Sign in to edit your profile.</Typography>
      </Box>
    );
  }

  const initials = initialsFromName(user.full_name);
  const isCitizen = user.role === 'CITIZEN';

  return (
    <Box
      sx={{
        py: { xs: 3, sm: 5 },
        px: 2,
        minHeight: '70vh',
        background: (t) =>
          `radial-gradient(ellipse 80% 50% at 50% -20%, ${alpha(t.palette.primary.main, 0.22)}, transparent), radial-gradient(ellipse 60% 40% at 100% 50%, ${alpha(t.palette.secondary?.main ?? t.palette.warning.main, 0.12)}, transparent), ${t.palette.grey[100]}`,
      }}
    >
      <Paper
        elevation={0}
        sx={{
          maxWidth: 920,
          mx: 'auto',
          borderRadius: 4,
          overflow: 'hidden',
          boxShadow: `0 24px 48px ${alpha(theme.palette.common.black, 0.12)}`,
          border: `1px solid ${alpha(theme.palette.divider, 0.6)}`,
          display: 'flex',
          flexDirection: { xs: 'column', md: 'row' },
        }}
      >
        {/* Identity strip */}
        <Box
          sx={{
            flex: { md: '0 0 300px' },
            background: heroGradient,
            color: 'common.white',
            p: { xs: 3, md: 4 },
            position: 'relative',
            overflow: 'hidden',
          }}
        >
          <Box
            sx={{
              position: 'absolute',
              inset: 0,
              opacity: 0.15,
              backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
            }}
          />
          <Stack spacing={2.5} sx={{ position: 'relative' }}>
            <Stack direction="row" alignItems="center" spacing={1}>
              <AutoAwesome sx={{ fontSize: 20, opacity: 0.95 }} />
              <Typography variant="overline" letterSpacing={2} sx={{ opacity: 0.9 }}>
                Your profile
              </Typography>
            </Stack>

            <Avatar
              sx={{
                width: 88,
                height: 88,
                fontSize: 32,
                fontWeight: 700,
                bgcolor: alpha('#fff', 0.2),
                border: `3px solid ${alpha('#fff', 0.35)}`,
                boxShadow: `0 8px 32px ${alpha('#000', 0.2)}`,
              }}
            >
              {initials || '?'}
            </Avatar>

            <Box>
              <Typography variant="h5" fontWeight={800} sx={{ lineHeight: 1.2 }}>
                {user.full_name}
              </Typography>
              <Typography variant="body2" sx={{ mt: 0.5, opacity: 0.88 }}>
                Shape how others see you in SafeHaven.
              </Typography>
            </Box>

            <Stack direction="row" flexWrap="wrap" gap={1}>
              <Chip
                label={user.role}
                size="small"
                sx={{
                  bgcolor: alpha('#fff', 0.2),
                  color: 'common.white',
                  fontWeight: 600,
                  border: `1px solid ${alpha('#fff', 0.25)}`,
                }}
              />
              {isCitizen && (
                <Chip
                  icon={<EventBusyOutlined sx={{ color: 'inherit !important', fontSize: 18 }} />}
                  label={`${user.no_show_count} no-shows`}
                  size="small"
                  sx={{
                    bgcolor: alpha('#000', 0.15),
                    color: 'common.white',
                    fontWeight: 500,
                  }}
                />
              )}
            </Stack>
          </Stack>
        </Box>

        {/* Form */}
        <Box
          component="form"
          onSubmit={handleSubmit(onSubmit)}
          sx={{
            flex: 1,
            p: { xs: 3, sm: 4 },
            bgcolor: 'background.paper',
          }}
        >
          <Stack spacing={0.5} sx={{ mb: 3 }}>
            <Typography variant="h5" fontWeight={700}>
              Edit details
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Update your name, phone, and optionally set a new password in one go.
            </Typography>
          </Stack>

          {error && (
            <Alert severity="error" sx={{ mb: 2, borderRadius: 2 }} onClose={() => setError(null)}>
              {error}
            </Alert>
          )}
          {success && (
            <Alert severity="success" sx={{ mb: 2, borderRadius: 2 }} onClose={() => setSuccess(null)}>
              {success}
            </Alert>
          )}

          <Stack spacing={2.25}>
            <Controller
              name="full_name"
              control={control}
              render={({ field }) => (
                <TextField
                  {...field}
                  label="Full name"
                  fullWidth
                  disabled={loading}
                  error={!!errors.full_name}
                  helperText={errors.full_name?.message}
                  slotProps={{
                    input: {
                      startAdornment: (
                        <InputAdornment position="start">
                          <PersonOutline color="action" />
                        </InputAdornment>
                      ),
                    },
                  }}
                />
              )}
            />
            <Controller
              name="phone_number"
              control={control}
              render={({ field }) => (
                <TextField
                  {...field}
                  label="Phone number"
                  placeholder="0501234567"
                  fullWidth
                  disabled={loading}
                  error={!!errors.phone_number}
                  helperText={errors.phone_number?.message}
                  slotProps={{
                    input: {
                      startAdornment: (
                        <InputAdornment position="start">
                          <Phone color="action" />
                        </InputAdornment>
                      ),
                    },
                  }}
                />
              )}
            />
            <Controller
              name="new_password"
              control={control}
              render={({ field }) => (
                <TextField
                  {...field}
                  label="New password (optional)"
                  type={showPw ? 'text' : 'password'}
                  fullWidth
                  disabled={loading}
                  error={!!errors.new_password}
                  helperText={errors.new_password?.message ?? 'Leave blank to keep your current password'}
                  slotProps={{
                    input: {
                      startAdornment: (
                        <InputAdornment position="start">
                          <LockOutlined color="action" />
                        </InputAdornment>
                      ),
                      endAdornment: (
                        <InputAdornment position="end">
                          <IconButton onClick={() => setShowPw((v) => !v)} edge="end" aria-label="toggle password">
                            {showPw ? <VisibilityOff /> : <Visibility />}
                          </IconButton>
                        </InputAdornment>
                      ),
                    },
                  }}
                />
              )}
            />
            <Controller
              name="confirm_password"
              control={control}
              render={({ field }) => (
                <TextField
                  {...field}
                  label="Confirm new password"
                  type={showPw ? 'text' : 'password'}
                  fullWidth
                  disabled={loading}
                  error={!!errors.confirm_password}
                  helperText={errors.confirm_password?.message}
                  slotProps={{
                    input: {
                      startAdornment: (
                        <InputAdornment position="start">
                          <LockOutlined color="action" />
                        </InputAdornment>
                      ),
                    },
                  }}
                />
              )}
            />
          </Stack>

          <Button
            type="submit"
            variant="contained"
            size="large"
            fullWidth
            disabled={loading || !isDirty}
            sx={{
              mt: 2,
              py: 1.5,
              borderRadius: 2,
              fontWeight: 700,
              boxShadow: `0 8px 24px ${alpha(theme.palette.primary.main, 0.35)}`,
            }}
            startIcon={loading ? <CircularProgress size={20} color="inherit" /> : null}
          >
            {loading ? 'Saving…' : 'Save profile'}
          </Button>
        </Box>
      </Paper>
    </Box>
  );
}
