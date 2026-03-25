import {
  Box,
  Typography,
  Card,
  CardContent,
  Chip,
  Button,
  CircularProgress,
  Alert,
  LinearProgress,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { useNeeds } from '../hooks/useNeeds';
import type { NeedPriority } from '../types';

const priorityColor: Record<NeedPriority, 'error' | 'warning' | 'info' | 'default'> = {
  CRITICAL: 'error',
  HIGH: 'warning',
  NORMAL: 'info',
  LOW: 'default',
};

interface Props {
  shelterId: string;
}

export default function NeedsList({ shelterId }: Props) {
  const { needs, loading, error } = useNeeds(shelterId);
  const navigate = useNavigate();

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 3 }}>
        <CircularProgress size={28} />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error.message}</Alert>;
  }

  if (needs.length === 0) {
    return (
      <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
        No needs listed for this shelter.
      </Typography>
    );
  }

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1.5 }}>
      {needs.map((need) => {
        const filled = need.current_quantity + need.quantity_pledged;
        const progress = Math.min(Math.round((filled / need.quantity_needed) * 100), 100);
        const remaining = Math.max(need.quantity_needed - filled, 0);

        return (
          <Card key={need.id} variant="outlined" sx={{ borderRadius: 2 }}>
            <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 1, mb: 1 }}>
                <Box sx={{ minWidth: 0 }}>
                  <Typography fontWeight={700} noWrap>{need.title}</Typography>
                  <Typography variant="body2" color="text.secondary">
                    {need.quantity_pledged} pledged · {remaining} still needed
                  </Typography>
                </Box>
                <Chip
                  label={need.priority}
                  size="small"
                  color={priorityColor[need.priority]}
                  sx={{ flexShrink: 0, fontWeight: 600 }}
                />
              </Box>

              <LinearProgress
                variant="determinate"
                value={progress}
                sx={{ borderRadius: 1, mb: 1.5, height: 6 }}
              />

              <Button
                variant="outlined"
                size="small"
                fullWidth
                onClick={() => navigate(`/shelters/${shelterId}/needs/${need.id}/pledges`)}
              >
                Pledge
              </Button>
            </CardContent>
          </Card>
        );
      })}
    </Box>
  );
}
