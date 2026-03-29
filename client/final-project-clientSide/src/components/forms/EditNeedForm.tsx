import { useEffect, useMemo, useRef, useState, type ComponentProps } from 'react';
import { useForm, Controller, type FieldNamesMarkedBoolean } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  CircularProgress,
  Divider,
  MenuItem,
  Paper,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import { EditOutlined } from '@mui/icons-material';
import { createNeedSchema, type CreateNeedFormData } from '../../schemas/need.schema';
import { needApi } from '../../api/need';
import { categoryApi } from '../../api/category';
import type { CategoryResponse, UpdateNeedRequest } from '../../types';
import { toast } from 'sonner';
import DeleteNeedButton from '../buttons/DeleteNeedButton';

export type EditNeedFormProps = {
  shelterId: string;
  needId: string;
  onSuccess?: () => void;
  /** After successful delete (e.g. navigate to needs list). */
  onDeleted?: () => void;
};

const PRIORITY_OPTIONS: CreateNeedFormData['priority'][] = [
  'LOW',
  'NORMAL',
  'HIGH',
  'CRITICAL',
];

function buildUpdateNeedPayload(
  data: CreateNeedFormData,
  dirty: FieldNamesMarkedBoolean<CreateNeedFormData>,
): UpdateNeedRequest | null {
  const body: UpdateNeedRequest = {};
  if (dirty.title) body.title = data.title;
  if (dirty.description) body.description = data.description;
  if (dirty.category_id) body.category_id = data.category_id;
  if (dirty.quantity_needed) body.quantity_needed = data.quantity_needed;
  if (dirty.current_quantity) body.current_quantity = data.current_quantity;
  if (dirty.priority) body.priority = data.priority;
  return Object.keys(body).length > 0 ? body : null;
}

function normalizePriority(value: string): CreateNeedFormData['priority'] {
  return PRIORITY_OPTIONS.includes(value as CreateNeedFormData['priority'])
    ? (value as CreateNeedFormData['priority'])
    : 'NORMAL';
}

function needToFormDefaults(need: {
  title: string;
  description: string;
  category_id: string;
  quantity_needed: number;
  current_quantity: number;
  priority: string;
}): CreateNeedFormData {
  return {
    title: need.title,
    description: need.description,
    category_id: need.category_id,
    quantity_needed: need.quantity_needed,
    current_quantity: need.current_quantity,
    priority: normalizePriority(need.priority),
  };
}

export default function EditNeedForm({ shelterId, needId, onSuccess, onDeleted }: EditNeedFormProps) {
  const [categories, setCategories] = useState<CategoryResponse[]>([]);
  const [categoriesLoading, setCategoriesLoading] = useState(true);
  const [categoriesError, setCategoriesError] = useState<string | null>(null);
  const [needLoading, setNeedLoading] = useState(true);
  const [needError, setNeedError] = useState<string | null>(null);
  const [quantityPledged, setQuantityPledged] = useState(0);
  const [submitLoading, setSubmitLoading] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [addCategoryLoading, setAddCategoryLoading] = useState(false);
  const [addCategoryError, setAddCategoryError] = useState<string | null>(null);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const paperFocusedRef = useRef(false);
  const closeDropdownRef = useRef(() => {
    setDropdownOpen(false);
    paperFocusedRef.current = false;
  });
  closeDropdownRef.current = () => {
    setDropdownOpen(false);
    paperFocusedRef.current = false;
  };

  const {
    register,
    handleSubmit,
    control,
    reset,
    setValue,
    watch,
    formState: { errors, dirtyFields, isDirty },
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

  const selectedCategoryId = watch('category_id');
  const titleWatch = watch('title');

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

  useEffect(() => {
    let cancelled = false;
    (async () => {
      setNeedLoading(true);
      setNeedError(null);
      setSubmitError(null);
      try {
        const need = await needApi.getNeedById(shelterId, needId);
        if (cancelled) return;
        setQuantityPledged(need.quantity_pledged ?? 0);
        reset(needToFormDefaults(need));
      } catch (e) {
        if (!cancelled) {
          setQuantityPledged(0);
          setNeedError(
            e instanceof Error && e.message.trim() ? e.message.trim() : 'Could not load need',
          );
        }
      } finally {
        if (!cancelled) setNeedLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [shelterId, needId, reset]);

  const handleAddCategory = async (name: string) => {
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
      setDropdownOpen(false);
      paperFocusedRef.current = false;
      toast.success(`Category "${created.name}" added`);
    } catch (e) {
      setAddCategoryError(
        e instanceof Error && e.message.trim() ? e.message.trim() : 'Could not add category',
      );
    } finally {
      setAddCategoryLoading(false);
    }
  };

  const handleAddCategoryRef = useRef(handleAddCategory);
  handleAddCategoryRef.current = handleAddCategory;

  const CategoryPaper = useMemo(() => {
    return function CategoryPaperInner({ children, ...props }: ComponentProps<typeof Paper>) {
      const [localInput, setLocalInput] = useState('');
      const canCreate = localInput.trim().length >= 2;

      const doCreate = () => {
        if (!canCreate) return;
        void handleAddCategoryRef.current(localInput.trim());
        setLocalInput('');
      };

      return (
        <Paper {...props}>
          {children}
          <Divider />
          <Box
            sx={{ p: 1 }}
            onMouseDown={() => {
              paperFocusedRef.current = true;
            }}
            onBlur={(e) => {
              if (!e.currentTarget.contains(e.relatedTarget as Node)) {
                closeDropdownRef.current();
              }
            }}
          >
            <Stack direction="row" spacing={1} alignItems="center">
              <TextField
                size="small"
                fullWidth
                placeholder="New category name..."
                value={localInput}
                onChange={(e) => setLocalInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') {
                    e.preventDefault();
                    doCreate();
                  }
                }}
                slotProps={{ htmlInput: { maxLength: 50 } }}
              />
              <Button
                size="small"
                variant="outlined"
                disabled={!canCreate}
                onMouseDown={(e) => e.preventDefault()}
                onClick={doCreate}
                sx={{ flexShrink: 0 }}
              >
                Create
              </Button>
            </Stack>
          </Box>
        </Paper>
      );
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const onSubmit = async (data: CreateNeedFormData) => {
    setSubmitError(null);
    const patch = buildUpdateNeedPayload(data, dirtyFields);
    if (!patch) {
      toast.info('No changes to save.');
      return;
    }
    setSubmitLoading(true);
    try {
      const updated = await needApi.updateNeed(shelterId, needId, patch);
      reset(needToFormDefaults(updated));
      toast.success(`Updated: ${updated.title}`);
      onSuccess?.();
    } catch (e) {
      const msg =
        e instanceof Error && e.message.trim() ? e.message.trim() : 'Failed to update need';
      setSubmitError(msg);
      toast.error(msg);
    } finally {
      setSubmitLoading(false);
    }
  };

  if (needLoading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (needError) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
        <Alert severity="error" sx={{ maxWidth: 560, width: '100%' }}>
          {needError}
        </Alert>
      </Box>
    );
  }

  return (
    <Box sx={{ display: 'flex', justifyContent: 'center', py: 4, px: 2 }}>
      <Paper elevation={3} sx={{ p: 4, width: '100%', maxWidth: 560, borderRadius: 2 }}>
        <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', mb: 3 }}>
          <Box sx={{ bgcolor: 'primary.main', borderRadius: '50%', p: 1.5, mb: 1, display: 'flex' }}>
            <EditOutlined sx={{ color: 'white' }} />
          </Box>
          <Typography variant="h5" fontWeight={600}>
            Edit need
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
            Update this shelter need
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

        {submitError && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setSubmitError(null)}>
            {submitError}
          </Alert>
        )}

        {addCategoryError && (
          <Alert severity="error" sx={{ mb: 2 }} onClose={() => setAddCategoryError(null)}>
            {addCategoryError}
          </Alert>
        )}

        <Box
          component="form"
          onSubmit={handleSubmit(onSubmit)}
          sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}
        >
          <TextField
            label="Title"
            fullWidth
            {...register('title')}
            error={!!errors.title}
            helperText={errors.title?.message}
            disabled={submitLoading}
          />
          <TextField
            label="Description"
            fullWidth
            multiline
            minRows={3}
            {...register('description')}
            error={!!errors.description}
            helperText={errors.description?.message}
            disabled={submitLoading}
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
                disabled={categoriesLoading || addCategoryLoading || submitLoading}
                open={dropdownOpen}
                onOpen={() => setDropdownOpen(true)}
                onClose={(_, reason) => {
                  if (reason === 'blur' && paperFocusedRef.current) return;
                  setDropdownOpen(false);
                  paperFocusedRef.current = false;
                }}
                slots={{ paper: CategoryPaper }}
                slotProps={{
                  popper: { placement: 'bottom-start', modifiers: [{ name: 'flip', enabled: false }] },
                  listbox: { style: { maxHeight: 180, overflowY: 'auto' } },
                }}
                renderInput={(params) => (
                  <TextField
                    {...params}
                    label="Category"
                    error={!!errors.category_id}
                    helperText={errors.category_id?.message}
                    slotProps={{
                      input: {
                        ...params.InputProps,
                        endAdornment: (
                          <>
                            {addCategoryLoading && <CircularProgress size={18} />}
                            {params.InputProps.endAdornment}
                          </>
                        ),
                      },
                    }}
                  />
                )}
              />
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
              disabled={submitLoading}
            />
            <TextField
              label="Current quantity (on hand)"
              type="number"
              fullWidth
              inputProps={{ min: 0, step: 1 }}
              {...register('current_quantity')}
              error={!!errors.current_quantity}
              helperText={errors.current_quantity?.message}
              disabled={submitLoading}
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
                disabled={submitLoading}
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
            disabled={submitLoading || categoriesLoading || !selectedCategoryId || !isDirty}
            sx={{ mt: 1 }}
            startIcon={submitLoading ? <CircularProgress size={20} color="inherit" /> : null}
          >
            {submitLoading ? 'Saving…' : 'Save changes'}
          </Button>

          {onDeleted && (
            <>
              <Divider sx={{ my: 2 }} />
              <DeleteNeedButton
                shelterId={shelterId}
                needId={needId}
                needTitle={titleWatch}
                quantityPledged={quantityPledged}
                onDeleted={onDeleted}
                fullWidth
              />
            </>
          )}
        </Box>
      </Paper>
    </Box>
  );
}
