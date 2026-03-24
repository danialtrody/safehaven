import { Box, Typography } from "@mui/material";
import HomeWorkIcon from "@mui/icons-material/HomeWork";

export default function AppLogo() {

  return (
    <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
      <HomeWorkIcon sx={{ color: "white" }} />
      <Typography variant="h6" fontWeight={700} color="white">
        Shelter App
      </Typography>
    </Box>
  );
}
