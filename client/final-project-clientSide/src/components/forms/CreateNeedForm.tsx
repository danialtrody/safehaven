import { useEffect, useState } from 'react';
import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Box,
  Button,
  TextField,
  Typography,
  Paper,
  Alert,
  CircularProgress,
  MenuItem,
  Stack,
} from '@mui/material';
import { PlaylistAddCheckOutlined } from '@mui/icons-material';
import { createNeedSchema, type CreateNeedFormData } from '../../schemas/need.schema';
import { needApi } from '../../api/need';
import { categoryApi } from '../../api/category';
import type { CategoryResponse } from '../../types';

export type CreateNeedFormProps = {
  /** Shelter id from route params (or pass explicitly when reusing the form). */
  shelterId: string;
  /** Called after a successful create (e.g. navigate away). */
  onSuccess?: () => void;
};

const PRIORITY_OPTIONS: CreateNeedFormData['priority'][] = [
  'LOW',
  'NORMAL',
  'HIGH',
  'CRITICAL',
];

export default function CreateNeedForm({ shelterId, onSuccess }: CreateNeedFormProps) {
  const [categories, setCategories] = useState<CategoryResponse[]>([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);
  const [categoriesError, setCategoriesError] = useState<string | null>(null);
  const [submitLoading, setSubmitLoading] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    control,
    reset,
    formState: { errors },
  } = useForm<CreateNeedFormData>({
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    resolver: zodResolver(createNeedSchema) as any,
    defaultValues: {
      title: '',
      description: '',
      category_id: '',
      quantity_needed: 1,
      current_quantity: 0,
      priority: 'NORMAL',
    },
  });

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setCategoriesLoading(true);
      setCategoriesError(null);
      try {
        const res = await categoryApi.list({ page: 1, limit: 100 });
        if (!cancelled) setCategories(res.categories ?? []);
      } catch (e) {
        if (!cancelled) {
          setCategoriesError(e instanceof Error ? e.message : 'Could not load categories');
        }
      } finally {
        if (!cancelled) setCategoriesLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const onSubmit = async (data: CreateNeedFormData) => {
    setSubmitError(null);
    setSuccess(null);
    setSubmitLoading(true);
    try {
      await needApi.createNeed(shelterId, {
        title: data.title,
        description: data.description,
        category_id: data.category_id,
        quantity_needed: data.quantity_needed,
        current_quantity: data.current_quantity,
        priority: data.priority,
      });
      reset({
        title: '',
        description: '',
        category_id: '',
        quantity_needed: 1,
        current_quantity: 0,
        priority: 'NORMAL',
      });
      setSuccess('Need created successfully.');
      onSuccess?.();
    } catch (e) {
      setSuccess(null);
      setSubmitError(e instanceof Error ? e.message : 'Failed to create need');
    } finally {
      setSubmitLoading(false);
    }
  };

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
      <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 560, borderRadius: 2 }}>
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
          <Box sx={{ bgcolor: 'primary.main', borderRadius: '50%', p: 1.5, mb: 1, display: 'flex' }}>
            <PlaylistAddCheckOutlined sx={{ color: 'white' }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>
            Create need
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Add a new need for this shelter (managers only).
          </Typography>
        </Box>

        {categoriesLoading && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 2 }}>
            <CircularProgress size={28} />
          </Box>
        )}
        {categoriesError && (
          <Alert severity="warning" sx={{ mb: 2 }}>
            {categoriesError}
          </Alert>
        )}
        {!categoriesLoading && categories.length === 0 && !categoriesError && (
          <Alert severity="info" sx={{ mb: 2 }}>
            No categories returned from the server. Add categories (e.g. via POST /categories as a manager) first.
          </Alert>
        )}

        {submitError && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setSubmitError(null)}>
            {submitError}
          </Alert>
        )}
        {success && (
          <Alert severity="success" sx={{ mb: 2 }} onClose={() => setSuccess(null)}>
            {success}
          </Alert>
        )}

        <Box component="form" onSubmit={handleSubmit(onSubmit)} sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          <TextField
            label="Title"
            fullWidth
            {...register('title')}
            error={!!errors.title}
            helperText={errors.title?.message}
          />
          <TextField
            label="Description"
            fullWidth
            multiline
            minRows={3}
            {...register('description')}
            error={!!errors.description}
            helperText={errors.description?.message}
          />

          <Controller
            name="category_id"
            control={control}
            render={({ field }) => (
              <TextField
                {...field}
                select
                label="Category"
                fullWidth
                error={!!errors.category_id}
                helperText={errors.category_id?.message}
                disabled={categories.length === 0}
              >
                <MenuItem value="" disabled>
                  Select category
                </MenuItem>
                {categories.map((c) => (
                  <MenuItem key={c.id} value={c.id}>
                    {c.name}
                  </MenuItem>
                ))}
              </TextField>
            )}
          />

          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={2}>
            <TextField
              label="Quantity needed"
              type="number"
              fullWidth
              inputProps={{ min: 1, step: 1 }}
              {...register('quantity_needed')}
              error={!!errors.quantity_needed}
              helperText={errors.quantity_needed?.message}
            />
            <TextField
              label="Current quantity (on hand)"
              type="number"
              fullWidth
              inputProps={{ min: 0, step: 1 }}
              {...register('current_quantity')}
              error={!!errors.current_quantity}
              helperText={errors.current_quantity?.message}
            />
          </Stack>

          <Controller
            name="priority"
            control={control}
            render={({ field }) => (
              <TextField
                {...field}
                select
                label="Priority"
                fullWidth
                error={!!errors.priority}
                helperText={errors.priority?.message}
              >
                {PRIORITY_OPTIONS.map((p) => (
                  <MenuItem key={p} value={p}>
                    {p}
                  </MenuItem>
                ))}
              </TextField>
            )}
          />

          <Button
            type="submit"
            variant="contained"
            size="large"
            fullWidth
            disabled={submitLoading || categoriesLoading || categories.length === 0}
            sx={{ mt: 1 }}
            startIcon={submitLoading ? <CircularProgress size={20} color="inherit" /> : null}
          >
            {submitLoading ? 'Creating…' : 'Create need'}
          </Button>
        </Box>
      </Paper>
    </Box>
  );
}
