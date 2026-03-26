import { useEffect, useState } from 'react';
import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  CircularProgress,
  MenuItem,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import { PlaylistAddCheckOutlined } from '@mui/icons-material';
import { createNeedSchema, type CreateNeedFormData } from '../../schemas/need.schema';
import { needApi } from '../../api/need';
import { categoryApi } from '../../api/category';
import type { CategoryResponse } from '../../types';
import { toast } from 'sonner';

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
  const [newCategoryName, setNewCategoryName] = useState('');
  const [addCategoryLoading, setAddCategoryLoading] = useState(false);
  const [addCategoryError, setAddCategoryError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    control,
    reset,
    setValue,
    watch,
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
        const res = await categoryApi.list();
        if (!cancelled) setCategories(res.categories ?? []);
      } catch (e) {
        if (!cancelled) {
          setCategoriesError(
            e instanceof Error && e.message.trim() ? e.message.trim() : 'Could not load categories',
          );
        }
      } finally {
        if (!cancelled) setCategoriesLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const selectedCategoryId = watch('category_id');

  const handleAddCategory = async () => {
    const name = newCategoryName.trim();
    if (name.length < 2 || name.length > 50) {
      setAddCategoryError('Category name must be between 2 and 50 characters.');
      return;
    }
    setAddCategoryLoading(true);
    setAddCategoryError(null);
    try {
      const created = await categoryApi.create({ name });
      setCategories((prev) => {
        if (prev.some((c) => c.id === created.id)) return prev;
        return [...prev, created].sort((a, b) => a.name.localeCompare(b.name));
      });
      setValue('category_id', created.id, { shouldValidate: true, shouldDirty: true });
      setNewCategoryName('');
      toast.success(`Category "${created.name}" added`);
    } catch (e) {
      setAddCategoryError(
        e instanceof Error && e.message.trim() ? e.message.trim() : 'Could not add category',
      );
    } finally {
      setAddCategoryLoading(false);
    }
  };

  const onSubmit = async (data: CreateNeedFormData) => {
    setSubmitError(null);
    setSubmitLoading(true);
    try {
      const created = await needApi.createNeed(shelterId, {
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
      toast.success(created.title);
      onSuccess?.();
    } catch (e) {
      setSubmitError(
        e instanceof Error && e.message.trim() ? e.message.trim() : 'Failed to create need',
      );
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
            No categories yet — type a name below and click <strong>Add category</strong>, or pick one after it appears in the list.
          </Alert>
        )}

        {submitError && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setSubmitError(null)}>
            {submitError}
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
              <Autocomplete<CategoryResponse, false, false, false>
                options={categories}
                getOptionLabel={(option) => option.name}
                isOptionEqualToValue={(a, b) => a.id === b.id}
                value={categories.find((c) => c.id === field.value) ?? null}
                onChange={(_, value) => field.onChange(value?.id ?? '')}
                disabled={categoriesLoading}
                renderInput={(params) => (
                  <TextField
                    {...params}
                    label="Category"
                    error={!!errors.category_id}
                    helperText={
                      errors.category_id?.message ??
                      'Choose from the list or add a new category below.'
                    }
                  />
                )}
              />
            )}
          />

          <Stack direction={{ xs: 'column', sm: 'row' }} spacing={1} alignItems={{ sm: 'flex-start' }}>
            <TextField
              label="New category name"
              placeholder="e.g. Hygiene kits"
              fullWidth
              size="small"
              value={newCategoryName}
              onChange={(e) => {
                setNewCategoryName(e.target.value);
                setAddCategoryError(null);
              }}
              disabled={categoriesLoading || addCategoryLoading}
              inputProps={{ maxLength: 50 }}
              helperText="2–50 characters."
            />
            <Button
              type="button"
              variant="outlined"
              size="medium"
              sx={{ flexShrink: 0, mt: { xs: 0, sm: 0.5 } }}
              disabled={
                categoriesLoading ||
                addCategoryLoading ||
                newCategoryName.trim().length < 2
              }
              onClick={() => void handleAddCategory()}
              startIcon={addCategoryLoading ? <CircularProgress size={18} color="inherit" /> : null}
            >
              {addCategoryLoading ? 'Adding…' : 'Add category'}
            </Button>
          </Stack>
          {addCategoryError && (
            <Alert severity="error" sx={{ mt: -1 }} onClose={() => setAddCategoryError(null)}>
              {addCategoryError}
            </Alert>
          )}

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
            disabled={submitLoading || categoriesLoading || !selectedCategoryId}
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
