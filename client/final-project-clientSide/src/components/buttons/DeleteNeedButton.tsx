import { useState } from 'react';
import {
  Button,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogContentText,
  DialogTitle,
  Tooltip,
} from '@mui/material';
import DeleteOutlineIcon from '@mui/icons-material/DeleteOutline';
import { needApi } from '../../api/need';
import { toast } from 'sonner';

export type DeleteNeedButtonProps = {
  shelterId: string;
  needId: string;
  /** Shown in the confirmation dialog. */
  needTitle?: string;
  /** When > 0, delete is blocked (matches server: cannot delete if pledges exist). */
  quantityPledged?: number;
  /** Called after a successful delete (e.g. navigate or refetch). */
  onDeleted: () => void;
  /** Button label (default: "Delete need"). */
  label?: string;
  size?: 'small' | 'medium' | 'large';
  variant?: 'text' | 'outlined' | 'contained';
  fullWidth?: boolean;
};

export default function DeleteNeedButton({
  shelterId,
  needId,
  needTitle,
  quantityPledged = 0,
  onDeleted,
  label = 'Delete need',
  size = 'medium',
  variant = 'outlined',
  fullWidth = false,
}: DeleteNeedButtonProps) {
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);

  const blockedByPledges = quantityPledged > 0;
  const titleSnippet = needTitle?.trim() ? `"${needTitle.trim()}"` : 'this need';

  const handleConfirm = async () => {
    setLoading(true);
    try {
      await needApi.deleteNeed(shelterId, needId);
      toast.success('Need deleted');
      setOpen(false);
      onDeleted();
    } catch (e) {
      toast.error(
        e instanceof Error && e.message.trim() ? e.message.trim() : 'Could not delete need',
      );
    } finally {
      setLoading(false);
    }
  };

  const trigger = (
    <Button
      color="error"
      variant={variant}
      size={size}
      fullWidth={fullWidth}
      startIcon={<DeleteOutlineIcon />}
      disabled={blockedByPledges}
      onClick={() => setOpen(true)}
    >
      {label}
    </Button>
  );

  return (
    <>
      {blockedByPledges ? (
        <Tooltip title="Cannot delete a need that has pledges.">
          <span style={fullWidth ? { display: 'block', width: '100%' } : undefined}>{trigger}</span>
        </Tooltip>
      ) : (
        trigger
      )}

      <Dialog open={open} onClose={() => !loading && setOpen(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Delete need?</DialogTitle>
        <DialogContent>
          <DialogContentText>
            This cannot be undone. Permanently delete {titleSnippet}?
          </DialogContentText>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setOpen(false)} disabled={loading}>
            Cancel
          </Button>
          <Button
            color="error"
            variant="contained"
            onClick={() => void handleConfirm()}
            disabled={loading}
            startIcon={loading ? <CircularProgress size={18} color="inherit" /> : null}
          >
            {loading ? 'Deleting…' : 'Delete'}
          </Button>
        </DialogActions>
      </Dialog>
    </>
  );
}
