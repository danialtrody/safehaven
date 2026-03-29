import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Chip,
  Button,
  CircularProgress,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
} from '@mui/material';
import BlockIcon from '@mui/icons-material/Block';
import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';
import type { Contributor, ContributorPledgeCounts } from '../types';

const COUNT_LABELS: { key: keyof ContributorPledgeCounts; label: string; color: 'success' | 'warning' | 'info' | 'error' | 'default' }[] = [
  { key: 'active',    label: 'Active',    color: 'success' },
  { key: 'pending',   label: 'Pending',   color: 'warning' },
  { key: 'fulfilled', label: 'Confirmed', color: 'info'    },
  { key: 'cancelled', label: 'Cancelled', color: 'error'   },
  { key: 'declined',  label: 'Declined',  color: 'error'   },
  { key: 'expired',   label: 'Expired',   color: 'default' },
];

interface Props {
  contributor: Contributor;
  onToggleBlock: (userId: string, currentlyBlocked: boolean) => Promise<unknown>;
}

export default function ContributorCard({ contributor, onToggleBlock }: Props) {
  const [loading, setLoading] = useState(false);
  const [confirmOpen, setConfirmOpen] = useState(false);

  const nonZeroCounts = COUNT_LABELS.filter(({ key }) => contributor.pledge_counts[key] > 0);

  async function handleConfirm() {
    (document.activeElement as HTMLElement)?.blur();
    setConfirmOpen(false);
    setLoading(true);
    try {
      await onToggleBlock(contributor.id, contributor.is_blocked);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <Card
        variant="outlined"
        sx={{
          borderRadius: 2,
          ...(contributor.is_blocked && {
            bgcolor: 'rgba(211, 47, 47, 0.06)',
            borderColor: 'error.light',
          }),
        }}
      >
        <CardContent sx={{ py: 1.5, '&:last-child': { pb: 1.5 } }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 1 }}>
            <Box sx={{ flex: 1 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                <Typography fontWeight={700}>{contributor.full_name}</Typography>
                {contributor.is_blocked && (
                  <Chip label="Blocked" color="error" size="small" sx={{ fontWeight: 700, height: 20, fontSize: 11 }} />
                )}
              </Box>
              <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                {contributor.phone_number}
              </Typography>

              {nonZeroCounts.length > 0 && (
                <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                  {nonZeroCounts.map(({ key, label, color }) => (
                    <Chip
                      key={key}
                      label={`${label}: ${contributor.pledge_counts[key]}`}
                      color={color}
                      size="small"
                      variant="outlined"
                      sx={{ fontSize: 11 }}
                    />
                  ))}
                </Box>
              )}
            </Box>

            <Button
              size="small"
              variant={contributor.is_blocked ? 'contained' : 'outlined'}
              color={contributor.is_blocked ? 'success' : 'error'}
              disabled={loading}
              startIcon={
                loading
                  ? <CircularProgress size={14} color="inherit" />
                  : contributor.is_blocked
                  ? <CheckCircleOutlineIcon fontSize="small" />
                  : <BlockIcon fontSize="small" />
              }
              onClick={() => {
                (document.activeElement as HTMLElement)?.blur();
                setConfirmOpen(true);
              }}
              sx={{ minWidth: 100, flexShrink: 0 }}
            >
              {contributor.is_blocked ? 'Unblock' : 'Block'}
            </Button>
          </Box>
        </CardContent>
      </Card>

      <Dialog open={confirmOpen} onClose={() => setConfirmOpen(false)}>
        <DialogTitle>
          {contributor.is_blocked ? 'Unblock User' : 'Block User'}
        </DialogTitle>
        <DialogContent>
          <DialogContentText>
            {contributor.is_blocked
              ? <>Are you sure you want to unblock <strong>{contributor.full_name}</strong>?</>
              : <>Are you sure you want to block <strong>{contributor.full_name}</strong>? All their active and pending pledges will be expired.</>
            }
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmOpen(false)}>Cancel</Button>
          <Button
            variant="contained"
            color={contributor.is_blocked ? 'success' : 'error'}
            onClick={handleConfirm}
          >
            {contributor.is_blocked ? 'Yes, unblock' : 'Yes, block'}
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
}
