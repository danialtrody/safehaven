import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

export const ProfilePage = () => {
  const { user, isAuthenticated } = useAuth();

  if (!isAuthenticated) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", mt: 6 }}>
        <Paper elevation={3} sx={{ p: 4, textAlign: "center", maxWidth: 400, width: "100%" }}>
          <Typography variant="h5" fontWeight={700} mb={2}>
            Profile
          </Typography>
          <Typography color="text.secondary" mb={3}>
            Please log in to view your profile.
          </Typography>
          <Button variant="contained" component={Link} to="/login" fullWidth>
            Go to Login
          </Button>
        </Paper>
      </Box>
    );
  }

  return (
    <Box sx={{ display: "flex", justifyContent: "center", mt: 4 }}>
      <Paper elevation={3} sx={{ p: 4, width: "100%", maxWidth: 400 }}>
        <Typography variant="h5" fontWeight={700} mb={3}>
          Profile
        </Typography>

        <Divider sx={{ mb: 2 }} />

        <Stack spacing={1.5}>
          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Name</Typography>
            <Typography fontWeight={600}>{user?.full_name}</Typography>
          </Stack>
          <Stack direction="row" justifyContent="space-between">
            <Typography color="text.secondary">Phone</Typography>
            <Typography fontWeight={600}>{user?.phone_number}</Typography>
          </Stack>
          <Stack direction="row" justifyContent="space-between" alignItems="center">
            <Typography color="text.secondary">Role</Typography>
            <Chip
              label={user?.role}
              color={user?.role === "MANAGER" ? "primary" : "default"}
              size="small"
            />
          </Stack>
        </Stack>
      </Paper>
    </Box>
  );
};
