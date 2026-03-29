import { alpha } from "@mui/material/styles";
import type { SxProps, Theme } from "@mui/material";

/**
 * Same look as hero "Search for a shelter": white fill, primary label, soft shadow.
 * Use with Button variant="contained" color="inherit".
 */
export const desktopNavSearchLikeSx: SxProps<Theme> = {
  fontSize: "0.875rem",
  fontWeight: 700,
  textTransform: "none",
  minHeight: 36,
  px: 2.5,
  py: 0.875,
  lineHeight: 1.2,
  borderRadius: 3,
  bgcolor: "common.white",
  color: "primary.main",
  boxShadow: `0 8px 24px ${alpha("#000", 0.2)}`,
  "&:hover": {
    bgcolor: alpha("#fff", 0.95),
    boxShadow: `0 8px 24px ${alpha("#000", 0.22)}`,
  },
};

/** @deprecated alias — same as search-like */
export const desktopNavButtonSx = desktopNavSearchLikeSx;
/** AppBar / primary strip */
export const desktopNavOutlinedOnPrimarySx = desktopNavSearchLikeSx;
/** Centered nav row on grey page */
export const desktopNavOutlinedOnPageSx = desktopNavSearchLikeSx;
/** Home / Register on primary bar */
export const desktopNavTextOnPrimarySx = desktopNavSearchLikeSx;

/** Mobile drawer: full-width nav actions */
export const drawerNavSearchLikeSx: SxProps<Theme> = {
  ...desktopNavSearchLikeSx,
  width: "100%",
};
