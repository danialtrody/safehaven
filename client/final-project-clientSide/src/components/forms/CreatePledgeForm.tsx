import {
  Box,
  Stack,
  Typography,
  TextField,
  Button,
  CircularProgress,
  Alert,
  Card,
  CardContent,
  Chip,
} from '@mui/material';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { pledgeSchema, type PledgeFormData } from '../../schemas/pledge.schema';
import { pledgeApi } from '../../api/pledges';
import type { Need } from '../../types';

const MOCK_NEEDS: Need[] = [
  { id: '1', name: 'Blankets', category: 'Clothing', required_quantity: 50 },
  { id: '2', name: 'Canned Food', category: 'Food', required_quantity: 200 },
  { id: '3', name: 'Water Bottles', category: 'Water', required_quantity: 100 },
  { id: '4', name: 'First Aid Kits', category: 'Medical', required_quantity: 20 },
  { id: '5', name: 'Winter Jackets', category: 'Clothing', required_quantity: 30 },
  { id: '6', name: 'Baby Formula', category: 'Food', required_quantity: 40 },
  { id: '7', name: 'Sleeping Bags', category: 'Bedding', required_quantity: 60 },
  { id: '8', name: 'Hygiene Kits', category: 'Hygiene', required_quantity: 75 },
];

// WILL USED WHEN CONNECT TO SERVER
// useEffect(() => {
//   async function fetchNeeds() {
//     try {
//       const needs = await api.get<Need[]>(`/shelters/${shelterId}/needs`);
//       setNeeds(needs);
//     } catch (err) {
//       console.error(err);
//     }
//   }
//   fetchNeeds();
// }, [shelterId]);


interface Props {
  shelterId: string;
  onSuccess: (needName: string) => void;
}

export default function CreatePledgeForm({ shelterId, onSuccess }: Props) {
  const [selectedNeed, setSelectedNeed] = useState<Need | null>(null);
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
    if (!selectedNeed) return;
    setSubmitting(true);
    setSubmitError(null);
    try {
      await pledgeApi.create(shelterId, selectedNeed.id, data);
      onSuccess(selectedNeed.name);
    } catch (err: any) {
      setSubmitError(err?.message ?? 'Failed to create pledge.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <Box>
      <Typography variant="subtitle1" fontWeight={700} sx={{ mb: 1.5 }}>
        1. Select a Need
      </Typography>
      <Stack spacing={1.5} sx={{ mb: 3, height: '260px', overflowY: 'auto', pr: 0.5 }}>
        {MOCK_NEEDS.map((need) => (
          <Card
            key={need.id}
            variant="outlined"
            onClick={() => setSelectedNeed(need)}
            sx={{
              flexShrink: 0,
              cursor: 'pointer',
              borderColor: selectedNeed?.id === need.id ? 'primary.main' : 'divider',
              borderWidth: selectedNeed?.id === need.id ? 2 : 1,
              bgcolor: selectedNeed?.id === need.id ? 'primary.50' : 'background.paper',
              transition: 'all 0.2s',
            }}
          >
            <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 1 }}>
                <Box sx={{ minWidth: 0 }}>
                  <Typography fontWeight={600} noWrap>{need.name}</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Needed: {need.required_quantity} units
                  </Typography>
                </Box>
                <Chip label={need.category} size="small" variant="outlined" sx={{ flexShrink: 0 }} />
              </Box>
            </CardContent>
          </Card>
        ))}
      </Stack>

      <Typography
        variant="subtitle1"
        fontWeight={700}
        sx={{ mb: 1.5, color: selectedNeed ? 'text.primary' : 'text.disabled' }}
      >
        2. Pledge Details
      </Typography>

      <Box component="form" onSubmit={handleSubmit(onSubmit)}>
        <Stack spacing={2}>
          <TextField
            label="Quantity"
            type="number"
            {...register('quantity')}
            error={!!errors.quantity}
            helperText={errors.quantity?.message}
            disabled={!selectedNeed}
            fullWidth
          />
          <TextField
            label="Deadline"
            type="date"
            {...register('deadline')}
            error={!!errors.deadline}
            helperText={errors.deadline?.message}
            disabled={!selectedNeed}
            fullWidth
            InputLabelProps={{ shrink: true }}
            inputProps={{ min: new Date().toISOString().split('T')[0] }}
          />

          {submitError && <Alert severity="error">{submitError}</Alert>}

          <Button
            type="submit"
            variant="contained"
            size="large"
            disabled={!selectedNeed || submitting}
          >
            {submitting ? <CircularProgress size={22} /> : 'Submit Pledge'}
          </Button>
        </Stack>
      </Box>
    </Box>
  );
}
