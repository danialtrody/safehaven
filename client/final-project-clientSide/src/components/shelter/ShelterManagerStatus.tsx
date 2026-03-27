import { Box, Chip, Typography } from "@mui/material";
import type { ShelterResponse } from "../../types";
import HomeIcon from "@mui/icons-material/Home";

interface ShelterProps {
  shelter: ShelterResponse;
}
export default function ShelterManagerStatus({ shelter }: ShelterProps) {
  const isOpen = shelter.status === "OPEN";

  return (
    <Box
      sx={{
        bgcolor: isOpen ? "#e8f5e9" : "#fdecea",
        px: 3,
        py: 2,
        display: "flex",
        alignItems: "center",
        gap: 2,
      }}
    >
      <Box
        sx={{
          bgcolor: "white",
          borderRadius: "50%",
          p: 1.5,
          display: "flex",
          boxShadow: 2,
        }}
      >
        <HomeIcon
          sx={{
            fontSize: 36,
            color: isOpen ? "success.main" : "error.light",
          }}
        />
      </Box>
      <Box>
        <Typography variant="h5" fontWeight={800} lineHeight={1.2}>
          {shelter.name}
        </Typography>
        <Chip
          label={shelter.status}
          color={isOpen ? "success" : "error"}
          sx={{ fontWeight: 700, mt: 0.5 }}
        />
      </Box>
    </Box>
  );
}
