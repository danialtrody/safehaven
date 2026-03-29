import { Box, Typography } from "@mui/material";
import HomeWorkIcon from "@mui/icons-material/HomeWork";
import { useNavigate } from "react-router-dom";

export default function AppLogo() {
  const navigate = useNavigate();

  return (
    <Box
      onClick={() => navigate("/")}
      sx={{ display: "flex", alignItems: "center", gap: 1, cursor: "pointer" }}
    >
      <HomeWorkIcon sx={{ color: "white" }} />
      <Typography variant="h6" fontWeight={700} color="white">
        Safe Haven
      </Typography>
    </Box>
  );
}
