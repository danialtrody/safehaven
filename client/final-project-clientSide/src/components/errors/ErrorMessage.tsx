import { Alert, Box } from "@mui/material";

interface ErrorProps {
  error: Error | null;
}

export default function ErrorMessage({ error }: ErrorProps) {
  return (
    <Box sx={{ maxWidth: 600, mx: "auto", py: 6, px: 2 }}>
      <Alert severity="error">{error?.message ?? "Shelter not found"}</Alert>
    </Box>
  );
}
