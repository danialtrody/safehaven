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
import type { NeedResponse, PledgeResponse } from '../../types';

const MOCK_NEEDS: NeedResponse[] = [
  
  { id: 'd99687ea-7a89-4ce8-9c37-b745dec656fa', title: 'Blankets', description: 'Winter blankets', category_id: 'cat-1', quantity_needed: 50, quantity_pledged: 10, current_quantity: 5, priority: 'HIGH' },
  { id: '2', title: 'Canned Food', description: 'Non-perishable food items', category_id: 'cat-2', quantity_needed: 200, quantity_pledged: 50, current_quantity: 30, priority: 'CRITICAL' },
  { id: '3', title: 'Water Bottles', description: 'Drinking water 1.5L', category_id: 'cat-2', quantity_needed: 100, quantity_pledged: 20, current_quantity: 15, priority: 'CRITICAL' },
  { id: '4', title: 'First Aid Kits', description: 'Basic medical supplies', category_id: 'cat-3', quantity_needed: 20, quantity_pledged: 5, current_quantity: 3, priority: 'HIGH' },
  { id: '5', title: 'Winter Jackets', description: 'Adult winter coats', category_id: 'cat-1', quantity_needed: 30, quantity_pledged: 8, current_quantity: 4, priority: 'NORMAL' },
  { id: '6', title: 'Baby Formula', description: 'Infant formula 0-6 months', category_id: 'cat-2', quantity_needed: 40, quantity_pledged: 10, current_quantity: 6, priority: 'CRITICAL' },
  { id: '7', title: 'Sleeping Bags', description: 'Insulated sleeping bags', category_id: 'cat-1', quantity_needed: 60, quantity_pledged: 15, current_quantity: 10, priority: 'HIGH' },
  { id: '8', title: 'Hygiene Kits', description: 'Soap, toothbrush, shampoo', category_id: 'cat-4', quantity_needed: 75, quantity_pledged: 20, current_quantity: 12, priority: 'NORMAL' },
  { id: '9', title: 'Diapers', description: 'Baby diapers size 2-4', category_id: 'cat-4', quantity_needed: 100, quantity_pledged: 30, current_quantity: 20, priority: 'HIGH' },
  { id: '10', title: 'Medications', description: 'Basic OTC medications', category_id: 'cat-3', quantity_needed: 25, quantity_pledged: 5, current_quantity: 2, priority: 'CRITICAL' },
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
  setCreatedPledge: (pledge: PledgeResponse) => void
}

export default function CreatePledgeForm({ shelterId, onSuccess, setCreatedPledge}: Props) {
  const [selectedNeed, setSelectedNeed] = useState<NeedResponse | null>(null);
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
      const pledge = await pledgeApi.create(shelterId, selectedNeed.id, data);
      
      console.log("Server response:", pledge);
      onSuccess(selectedNeed.title);
      setCreatedPledge(pledge)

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
                  <Typography fontWeight={600} noWrap>{need.title}</Typography>
                  <Typography variant="body2" color="text.secondary">
                    Needed: {need.quantity_needed} units
                  </Typography>
                </Box>
                <Chip label={need.priority} size="small" variant="outlined" sx={{ flexShrink: 0 }} />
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
