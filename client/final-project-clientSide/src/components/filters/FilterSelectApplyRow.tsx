import { Stack, Button, type SxProps, type Theme } from '@mui/material';
import type { ReactNode } from 'react';

/** First select: same width as Shelter needs / pledge filters (citizen). */
export const filterSelectFirstSx: SxProps<Theme> = {
  width: { xs: '100%', sm: 160 },
  minWidth: 0,
  flex: { sm: 1 },
};

/** Second select (category — slightly wider). */
export const filterSelectSecondSx: SxProps<Theme> = {
  width: { xs: '100%', sm: 180 },
  minWidth: 0,
  flex: { sm: 1 },
};

const applyBtnSx: SxProps<Theme> = {
  width: { xs: '100%', sm: 'auto' },
  alignSelf: { xs: 'stretch', sm: 'center' },
};

type Props = {
  first: ReactNode;
  second: ReactNode;
  onApply: () => void;
  /** @default 2 — use 3 for Shelter needs block */
  stackMb?: number;
};

/**
 * Shared layout: two filters + Apply — column on xs, row from sm (matches citizen Shelter needs).
 */
export default function FilterSelectApplyRow({ first, second, onApply, stackMb = 2 }: Props) {
  return (
    <Stack
      direction={{ xs: 'column', sm: 'row' }}
      spacing={1}
      sx={{ mb: stackMb }}
      alignItems={{ xs: 'stretch', sm: 'center' }}
      flexWrap="wrap"
      useFlexGap
    >
      {first}
      {second}
      <Button variant="contained" size="small" sx={applyBtnSx} onClick={onApply}>
        Apply
      </Button>
    </Stack>
  );
}
