import {
  Box,
  Typography,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Alert,
  Button,
  Stack,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
} from '@mui/material';
import React, { useEffect, useRef, useState } from 'react';
import type { PledgeResponse, PledgeStatus, UserRole } from '../types';
import { pledgeApi } from '../api/pledges';
import { pledgeStatusLabel } from '../utils/pledgeDisplay';
import { pledgeStatusActionButtonSx, uniformStatusChipSx } from '../theme/statusChipSx';

const statusColor: Record<PledgeStatus, 'success' | 'error' | 'info' | 'warning' | 'default'> = {
  ACTIVE: 'success',
  FULFILLED: 'info',
  PENDING: 'warning',
  CANCELLED: 'error',
  EXPIRED: 'default',
  DECLINED: 'error',
};

// Server rules:
// MANAGER: PENDING → ACTIVE | DECLINED, ACTIVE → FULFILLED
// CITIZEN: PENDING → CANCELLED, ACTIVE → CANCELLED
const MANAGER_ACTIONS: Partial<Record<PledgeStatus, { label: string; status: PledgeStatus; color: 'success' | 'error' | 'info' }[]>> = {
  PENDING: [
    { label: 'Approve', status: 'ACTIVE', color: 'success' },
    { label: 'Decline', status: 'DECLINED', color: 'error' },
  ],
  ACTIVE: [
    { label: 'Confirm', status: 'FULFILLED', color: 'info' },
  ],
};

const CITIZEN_ACTIONS: Partial<Record<PledgeStatus, { label: string; status: PledgeStatus; color: 'error' }[]>> = {
  PENDING: [{ label: 'Cancel', status: 'CANCELLED', color: 'error' }],
  ACTIVE: [{ label: 'Cancel', status: 'CANCELLED', color: 'error' }],
};

const CONFIRM_COPY: Record<string, {
  title: string;
  body: (needTitle?: string) => React.ReactNode;
  confirmLabel: string;
  confirmColor: 'error' | 'success' | 'info';
}> = {
  CANCELLED: {
    title: 'Cancel Pledge',
    body: (t) => <>Are you sure you want to cancel your pledge for <strong>{t}</strong>? This action cannot be undone.</>,
    confirmLabel: 'Yes, cancel it',
    confirmColor: 'error',
  },
  ACTIVE: {
    title: 'Approve Pledge',
    body: (t) => <>Are you sure you want to approve the pledge for <strong>{t}</strong>?</>,
    confirmLabel: 'Yes, approve',
    confirmColor: 'success',
  },
  DECLINED: {
    title: 'Decline Pledge',
    body: (t) => <>Are you sure you want to decline the pledge for <strong>{t}</strong>?</>,
    confirmLabel: 'Yes, decline',
    confirmColor: 'error',
  },
  FULFILLED: {
    title: 'Mark as confirmed',
    body: (t) => <>Are you sure you want to mark the pledge for <strong>{t}</strong> as confirmed?</>,
    confirmLabel: 'Yes, confirm',
    confirmColor: 'info',
  },
};

interface Props {
  pledges: PledgeResponse[];
  loading: boolean;
  error: Error | null;
  hasMore?: boolean;
  onLoadMore?: () => void;
  role?: UserRole;
  shelterId?: string;
  onStatusUpdated?: (pledgeId: string, newStatus: PledgeStatus) => void;
}

interface PendingAction {
  pledge: PledgeResponse;
  newStatus: PledgeStatus;
}

export default function PledgesList({ pledges, loading, error, hasMore, onLoadMore, role, shelterId, onStatusUpdated }: Props) {
  const sentinelRef = useRef<HTMLDivElement | null>(null);
  const [updatingId, setUpdatingId] = useState<string | null>(null);
  const [updateError, setUpdateError] = useState<string | null>(null);
  const [pendingAction, setPendingAction] = useState<PendingAction | null>(null);

  useEffect(() => {
    if (!onLoadMore || !hasMore) return;
    const observer = new IntersectionObserver(
      (entries) => { if (entries[0].isIntersecting) onLoadMore(); },
      { threshold: 0.1 }
    );
    if (sentinelRef.current) observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [onLoadMore, hasMore]);

  function handleActionClick(pledge: PledgeResponse, newStatus: PledgeStatus) {
    (document.activeElement as HTMLElement)?.blur();
    setPendingAction({ pledge, newStatus });
  }

  async function handleStatusChange(pledge: PledgeResponse, newStatus: PledgeStatus) {
    if (!shelterId) return;
    setPendingAction(null);
    setUpdatingId(pledge.id);
    setUpdateError(null);
    try {
      await pledgeApi.updateStatus(shelterId, pledge.need_id, pledge.id, newStatus);
      onStatusUpdated?.(pledge.id, newStatus);
    } catch (err) {
      setUpdateError((err as Error).message ?? 'Failed to update status');
    } finally {
      setUpdatingId(null);
    }
  }

  const actionsMap = role === 'MANAGER' ? MANAGER_ACTIONS : role === 'CITIZEN' ? CITIZEN_ACTIONS : null;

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
      {updateError && (
        <Alert severity="error" onClose={() => setUpdateError(null)}>
          {updateError}
        </Alert>
      )}

      {pledges.map((pledge) => {
        const pledgeActions = actionsMap?.[pledge.status] ?? [];
        const isUpdating = updatingId === pledge.id;

        return (
          <Card key={pledge.id} variant="outlined" sx={{ borderRadius: 2 }}>
            <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 1 }}>
                <Box>
                  {pledge.need_title && (
                    <Typography fontWeight={700}>{pledge.need_title}</Typography>
                  )}
                  <Typography variant="body2" color="text.secondary">
                    Quantity: {pledge.quantity}
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    Deadline: {new Date(pledge.deadline).toLocaleDateString()}
                  </Typography>
                </Box>

                <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 1 }}>
                  <Chip
                    label={pledgeStatusLabel(pledge.status)}
                    size="small"
                    color={statusColor[pledge.status]}
                    sx={uniformStatusChipSx}
                  />
                  {pledgeActions.length > 0 && (
                    <Stack direction="row" spacing={0.5}>
                      {pledgeActions.map((action) => (
                        <Button
                          key={action.status}
                          size="small"
                          variant="outlined"
                          color={action.color}
                          disabled={isUpdating}
                          onClick={() => handleActionClick(pledge, action.status)}
                          sx={pledgeStatusActionButtonSx}
                        >
                          {isUpdating ? <CircularProgress size={14} /> : action.label}
                        </Button>
                      ))}
                    </Stack>
                  )}
                </Box>
              </Box>
            </CardContent>
          </Card>
        );
      })}

      <div ref={sentinelRef} />

      {loading && (
        <Box sx={{ display: 'flex', justifyContent: 'center', py: 2 }}>
          <CircularProgress size={24} />
        </Box>
      )}

      <Dialog open={!!pendingAction} onClose={() => setPendingAction(null)}>
        <DialogTitle>{CONFIRM_COPY[pendingAction?.newStatus ?? 'CANCELLED'].title}</DialogTitle>
        <DialogContent>
          <DialogContentText>
            {CONFIRM_COPY[pendingAction?.newStatus ?? 'CANCELLED'].body(pendingAction?.pledge.need_title)}
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setPendingAction(null)}>No, go back</Button>
          <Button
            color={CONFIRM_COPY[pendingAction?.newStatus ?? 'CANCELLED'].confirmColor}
            variant="contained"
            disabled={!!updatingId}
            onClick={() => pendingAction && handleStatusChange(pendingAction.pledge, pendingAction.newStatus)}
          >
            {CONFIRM_COPY[pendingAction?.newStatus ?? 'CANCELLED'].confirmLabel}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
