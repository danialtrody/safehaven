import {
  Box,
  Typography,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Alert,
} from '@mui/material';
import { useEffect, useRef } from 'react';
import type { NeedResponse, PledgeResponse, PledgeStatus } from '../types';

const statusColor: Record<PledgeStatus, 'success' | 'error' | 'info' | 'warning' | 'default'> = {
  ACTIVE: 'success',
  FULFILLED: 'info',
  PENDING: 'warning',
  CANCELLED: 'error',
  EXPIRED: 'default',
  DECLINED: 'error',
};

interface Props {
  pledges: PledgeResponse[];
  loading: boolean;
  error: Error | null;
  needs?: NeedResponse[];
  hasMore?: boolean;
  onLoadMore?: () => void;
}

export default function PledgesList({ pledges, loading, error, needs = [], hasMore, onLoadMore }: Props) {
  const sentinelRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!onLoadMore || !hasMore) return;
    const observer = new IntersectionObserver(
      (entries) => { if (entries[0].isIntersecting) onLoadMore(); },
      { threshold: 0.1 }
    );
    if (sentinelRef.current) observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [onLoadMore, hasMore]);

  if (loading && pledges.length === 0) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', py: 3 }}>
        <CircularProgress size={28} />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error.message}</Alert>;
  }

  if (pledges.length === 0) {
    return (
      <Typography variant="body2" color="text.secondary" sx={{ py: 2 }}>
        No pledges found.
      </Typography>
    );
  }


  
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1.5 }}>
      {pledges.map((pledge) => (
        <Card key={pledge.id} variant="outlined" sx={{ borderRadius: 2 }}>
          <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 1 }}>
              <Box>
                {needs.length > 0 && (
                  <Typography fontWeight={700}>
                    {needs.find((n) => n.id === pledge.need_id)?.title ?? pledge.need_id}
                  </Typography>
                )}
                <Typography variant="body2" color="text.secondary">
                  Quantity: {pledge.quantity}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Deadline: {new Date(pledge.deadline).toLocaleDateString()}
                </Typography>
              </Box>
              <Chip
                label={pledge.status}
                size="small"
                color={statusColor[pledge.status]}
                sx={{ fontWeight: 600 }}
              />
            </Box>
          </CardContent>
        </Card>
      ))}

      <div ref={sentinelRef} />

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 2 }}>
          <CircularProgress size={24} />
        </Box>
      )}
    </Box>
  );
}
