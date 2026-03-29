import { Chip, Stack, Typography } from "@mui/material";
import type { SxProps, Theme } from "@mui/material";
import type { LoginResponse } from "../../types";

type Props = {
  user: LoginResponse;
  /** Tighter name chip (narrow mobile toolbar) */
  compact?: boolean;
  sx?: SxProps<Theme>;
};

/** Welcome line + role chip only (logout lives in drawer / desktop layout bar). */
export default function HeaderUserToolbar({ user, compact = false, sx }: Props) {
  return (
    <Stack
      direction="row"
      alignItems="center"
      spacing={compact ? 0.75 : 1}
      sx={sx}
    >
      <Typography
        variant="caption"
        sx={{
          color: "rgba(255,255,255,0.95)",
          fontWeight: 600,
          lineHeight: 1.2,
          maxWidth: compact ? 120 : 200,
          overflow: "hidden",
          textOverflow: "ellipsis",
          whiteSpace: "nowrap",
        }}
        title={`Welcome, ${user.full_name}`}
      >
        Welcome, {user.full_name}
      </Typography>
      <Chip
        label={user.role}
        size="small"
        sx={{
          height: compact ? 20 : 22,
          fontSize: compact ? "0.6rem" : "0.65rem",
          fontWeight: 700,
          color: "common.white",
          borderColor: "rgba(255,255,255,0.45)",
          bgcolor: "rgba(255,255,255,0.12)",
          "& .MuiChip-label": { px: compact ? 0.5 : 0.75 },
        }}
        variant="outlined"
      />
    </Stack>
  );
}
