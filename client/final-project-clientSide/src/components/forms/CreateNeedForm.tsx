import { useEffect, useMemo, useRef, useState } from 'react';
import { useForm, Controller } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Divider,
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
  shelterId: string;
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
  const [addCategoryLoading, setAddCategoryLoading] = useState(false);
  const [addCategoryError, setAddCategoryError] = useState<string | null>(null);
  const [confirmOpen, setConfirmOpen] = useState(false);
  const [pendingData, setPendingData] = useState<CreateNeedFormData | null>(null);
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const paperFocusedRef = useRef(false);
  const closeDropdownRef = useRef(() => { setDropdownOpen(false); paperFocusedRef.current = false; });
  closeDropdownRef.current = () => { setDropdownOpen(false); paperFocusedRef.current = false; };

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
    return () => { cancelled = true; };
  }, []);

  const selectedCategoryId = watch('category_id');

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

  // Stable ref so PaperComponent never remounts when handler changes
  const handleAddCategoryRef = useRef(handleAddCategory);
  handleAddCategoryRef.current = handleAddCategory;

  const addCategoryLoadingRef = useRef(addCategoryLoading);
  addCategoryLoadingRef.current = addCategoryLoading;

  // Created once — stable reference so Autocomplete never remounts the Paper
  const CategoryPaper = useMemo(() => {
    return function CategoryPaperInner({ children, ...props }: React.ComponentProps<typeof Paper>) {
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
            // Signal BEFORE blur fires that focus is moving into the footer
            onMouseDown={() => { paperFocusedRef.current = true; }}
            onBlur={(e) => {
              // If focus left the footer entirely → close dropdown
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
                  if (e.key === 'Enter') { e.preventDefault(); doCreate(); }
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

  const onSubmit = (data: CreateNeedFormData) => {
    setPendingData(data);
    setConfirmOpen(true);
  };

  const handleConfirm = async () => {
    if (!pendingData) return;
    setConfirmOpen(false);
    setSubmitError(null);
    setSubmitLoading(true);
    try {
      const created = await needApi.createNeed(shelterId, {
        title: pendingData.title,
        description: pendingData.description,
        category_id: pendingData.category_id,
        quantity_needed: pendingData.quantity_needed,
        current_quantity: pendingData.current_quantity,
        priority: pendingData.priority,
      });
      reset({ title: '', description: '', category_id: '', quantity_needed: 1, current_quantity: 0, priority: 'NORMAL' });
      setPendingData(null);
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
            Add a new need for your shelter.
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
                disabled={categoriesLoading || addCategoryLoading}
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
              slotProps={{ htmlInput: { min: 1, step: 1 } }}
              {...register('quantity_needed')}
              error={!!errors.quantity_needed}
              helperText={errors.quantity_needed?.message}
            />
            <TextField
              label="Current quantity (on hand)"
              type="number"
              fullWidth
              slotProps={{ htmlInput: { min: 0, step: 1 } }}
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

      <Dialog open={confirmOpen} onClose={() => setConfirmOpen(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Create need?</DialogTitle>
        <DialogContent dividers>
          <DialogContentText sx={{ mb: 1 }}>
            Are you sure you want to create the following need?
          </DialogContentText>
          {pendingData && (
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
              {([
                ['Title', pendingData.title],
                ['Category', categories.find((c) => c.id === pendingData.category_id)?.name ?? '—'],
                ['Description', pendingData.description],
                ['Quantity needed', pendingData.quantity_needed],
                ['Current quantity', pendingData.current_quantity],
                ['Priority', pendingData.priority],
              ] as [string, string | number][]).map(([label, value]) => (
                <Box key={label} sx={{ display: 'flex', gap: 1 }}>
                  <Typography variant="body2" color="text.secondary" sx={{ minWidth: 130 }}>
                    {label}:
                  </Typography>
                  <Typography variant="body2" fontWeight={600}>
                    {value}
                  </Typography>
                </Box>
              ))}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmOpen(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleConfirm}>Yes, create</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
