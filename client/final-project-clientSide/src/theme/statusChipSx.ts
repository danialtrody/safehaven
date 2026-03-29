import type { SxProps, Theme } from '@mui/material';

/**
 * Uniform chip box (height / min width / label) so OPEN, IN PROGRESS, CONFIRMED
 * and pledge statuses (ACTIVE, CONFIRMED, …) look the same size.
 */
export const uniformStatusChipSx: SxProps<Theme> = {
  height: 28,
  minWidth: 128,
  maxWidth: '100%',
  '& .MuiChip-label': {
    px: 1.25,
    py: 0,
    fontSize: '0.75rem',
    fontWeight: 600,
    lineHeight: 1.25,
    display: 'block',
    textAlign: 'center',
    width: '100%',
    boxSizing: 'border-box',
  },
};

/**
 * Same outer box as `uniformStatusChipSx` (128×28) so action buttons align with the status chip.
 */
export const pledgeStatusActionButtonSx: SxProps<Theme> = {
  minWidth: 128,
  width: 128,
  maxWidth: 128,
  height: 28,
  minHeight: 28,
  maxHeight: 28,
  py: 0,
  px: 1.25,
  fontSize: '0.75rem',
  fontWeight: 600,
  textTransform: 'none',
  lineHeight: 1.25,
  boxSizing: 'border-box',
};
