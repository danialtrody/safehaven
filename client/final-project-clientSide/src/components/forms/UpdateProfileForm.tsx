import { useEffect, useId, useMemo, useState } from 'react';
import { useForm } from 'react-hook-form';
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
import { authApi } from '../../api/auth';
import { useAuth } from '../../context/AuthContext';

function initialsFromName(name: string) {
  return name
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase() ?? '')
    .join('');
}

/** Heroicons v2 solid HandRaised — tiled as a subtle background (helping / reach-out gesture). */
const HELPING_HAND_PATH =
  'M10.5 1.875a1.125 1.125 0 0 1 2.25 0v8.219c.517.162 1.02.382 1.5.659V3.375a1.125 1.125 0 0 1 2.25 0v10.937a4.505 4.505 0 0 0-3.25 2.373 8.963 8.963 0 0 1 4-.935A.75.75 0 0 0 18 15v-2.266a3.368 3.368 0 0 1 .988-2.37 1.125 1.125 0 0 1 1.591 1.59 1.118 1.118 0 0 0-.329.79v3.006h-.005a6 6 0 0 1-1.752 4.007l-1.736 1.736a6 6 0 0 1-4.242 1.757H10.5a7.5 7.5 0 0 1-7.5-7.5V6.375a1.125 1.125 0 0 1 2.25 0v5.519c.46-.452.965-.832 1.5-1.141V3.375a1.125 1.125 0 0 1 2.25 0v6.526c.495-.1.997-.151 1.5-.151V1.875Z';

export default function UpdateProfileForm() {
  const theme = useTheme();
  const stripPatternId = useId().replace(/:/g, '');
  const { user, updateUser: syncSession } = useAuth();
  const [showPw, setShowPw] = useState(false);
  const [success, setSuccess] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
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
    setLoading(true);
    try {
      const updated = await authApi.updateUser(user.id, {
        full_name: data.full_name,
        phone_number: data.phone_number,
        ...(data.new_password && data.new_password.length > 0
          ? { password: data.new_password }
          : {}),
      });
      syncSession(updated);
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
              pointerEvents: 'none',
            }}
            aria-hidden
          >
            <svg width="100%" height="100%" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
              <defs>
                <pattern
                  id={stripPatternId}
                  x="0"
                  y="0"
                  width="72"
                  height="72"
                  patternUnits="userSpaceOnUse"
                >
                  <g fill="#ffffff" transform="translate(36, 36) rotate(-10) translate(-12, -12)">
                    <path d={HELPING_HAND_PATH} />
                  </g>
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill={`url(#${stripPatternId})`} />
            </svg>
          </Box>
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
            <TextField
              label="Full name"
              fullWidth
              {...register('full_name')}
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
            <TextField
              label="Phone number"
              placeholder="0501234567"
              fullWidth
              {...register('phone_number')}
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
            <TextField
              label="New password (optional)"
              type={showPw ? 'text' : 'password'}
              fullWidth
              {...register('new_password')}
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
            <TextField
              label="Confirm new password"
              type={showPw ? 'text' : 'password'}
              fullWidth
              {...register('confirm_password')}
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
          </Stack>

          <Button
            type="submit"
            variant="contained"
            size="large"
            fullWidth
            disabled={loading}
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
