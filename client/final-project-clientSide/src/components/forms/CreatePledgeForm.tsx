import {
  Box,
  Stack,
  TextField,
  Button,
  CircularProgress,
  Alert,
} from '@mui/material';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { pledgeSchema, type PledgeFormData } from '../../schemas/pledge.schema';
import { pledgeApi } from '../../api/pledges';

interface Props {
  shelterId: string;
  needId: string;
  onSuccess: (needName: string) => void;
}

export default function CreatePledgeForm({ shelterId, needId, onSuccess }: Props) {
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<PledgeFormData>({
    resolver: zodResolver(pledgeSchema) as any,
  });

  const onSubmit = async (data: PledgeFormData) => {
    setSubmitting(true);
    setSubmitError(null);
    try {
      await pledgeApi.create(shelterId, needId, data);
      onSuccess(needId);
    } catch (err: any) {
      setSubmitError(err?.message ?? 'Failed to create pledge.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Box component="form" onSubmit={handleSubmit(onSubmit)}>
      <Stack spacing={2}>
        <TextField
          label="Quantity"
          type="number"
          {...register('quantity')}
          error={!!errors.quantity}
          helperText={errors.quantity?.message}
          fullWidth
        />
        <TextField
          label="Deadline"
          type="date"
          {...register('deadline')}
          error={!!errors.deadline}
          helperText={errors.deadline?.message}
          fullWidth
          slotProps={{
            inputLabel: { shrink: true },
            htmlInput: { min: new Date().toISOString().split('T')[0] },
          }}
        />

        {submitError && <Alert severity="error">{submitError}</Alert>}

        <Button
          type="submit"
          variant="contained"
          size="large"
          disabled={submitting}
        >
          {submitting ? <CircularProgress size={22} /> : 'Submit Pledge'}
        </Button>
      </Stack>
    </Box>
  );
}
