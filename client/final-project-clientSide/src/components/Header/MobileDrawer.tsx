import {
  Box,
  Button,
  Divider,
  Drawer,
  IconButton,
  Stack,
  Typography,
} from "@mui/material";
import { Link } from "react-router-dom";
import CloseIcon from "@mui/icons-material/Close";
import type { LoginResponse } from "../../types";

interface MobileDrawerProps {
  open: boolean;
  onClose: () => void;
  isLoggedIn: boolean;
  user: LoginResponse | null;
  handleLogout: () => void;
}

export default function MobileDrawer({
  open,
  onClose,
  isLoggedIn,
  user,
  handleLogout,
}: MobileDrawerProps) {
  return (
    <Drawer
      anchor="right"
      open={open}
      onClose={onClose}
      PaperProps={{ sx: { width: 280 } }}
    >
      <Box sx={{ p: 2 }}>
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            mb: 2,
          }}
        >
          <Typography variant="h6" fontWeight={700}>
            Menu
          </Typography>
          <IconButton onClick={onClose} size="small">
            <CloseIcon />
          </IconButton>
        </Box>

        <Divider sx={{ mb: 2 }} />

        <Stack spacing={1}>
          <Button
            component={Link}
            to="/"
            fullWidth
            sx={{ justifyContent: "flex-start" }}
            onClick={onClose}
          >
            Home
          </Button>

          {isLoggedIn ? (
            <>
              {user?.role === "MANAGER" && (
                <Button
                  component={Link}
                  to={`/shelters/${user?.shelter_id}`}
                  variant="contained"
                  size="small"
                  fullWidth
                  onClick={onClose}
                >
                  View My Shelter
                </Button>
              )}

              {user?.role === "CITIZEN" && (
                <Button
                  component={Link}
                  to="/my-pledges"
                  variant="contained"
                  size="small"
                  fullWidth
                  onClick={onClose}
                >
                  My Pledges
                </Button>
              )}

              <Button variant="outlined" color="error" fullWidth onClick={handleLogout}>
                Logout
              </Button>
            </>
          ) : (
            <>
              <Button
                component={Link}
                to="/login"
                variant="outlined"
                fullWidth
                onClick={onClose}
              >
                Login
              </Button>
              <Button
                component={Link}
                to="/register"
                variant="contained"
                color="success"
                fullWidth
                onClick={onClose}
              >
                Register
              </Button>
            </>
          )}
        </Stack>
      </Box>
    </Drawer>
  );
}
