import { Button } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { useNavigate } from "react-router-dom";

export default function BackToDaDashboard() {
  const navigate = useNavigate();
  return (
    <Button
      startIcon={<ArrowBackIcon />}
      onClick={() => navigate("/dashboard")}
      sx={{ mb: 1 }}
    >
      Back to Dashboard
    </Button>
  );
}
