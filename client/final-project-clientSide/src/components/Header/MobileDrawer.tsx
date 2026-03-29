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
import { drawerNavSearchLikeSx } from "./navButtonSx";

interface MobileDrawerProps {
  open: boolean;
  onClose: () => void;
  isLoggedIn: boolean;
  user: LoginResponse | null;
  pathname: string;
  handleLogout: () => void;
}

export default function MobileDrawer({
  open,
  onClose,
  isLoggedIn,
  user,
  pathname,
  handleLogout,
}: MobileDrawerProps) {
  const isProfilePage = pathname === "/profile";
  const isDashboardPage = pathname === "/dashboard";
  const canSeeDashboard = user?.role === "MANAGER" || user?.role === "CITIZEN";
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
            variant="contained"
            color="inherit"
            fullWidth
            size="medium"
            sx={drawerNavSearchLikeSx}
            onClick={onClose}
          >
            Home
          </Button>

          {isLoggedIn ? (
            <>
              {user?.role === "MANAGER" && user.shelter_id && (
                <Button
                  component={Link}
                  to={`/shelters/${user.shelter_id}`}
                  variant="contained"
                  color="inherit"
                  fullWidth
                  size="medium"
                  sx={drawerNavSearchLikeSx}
                  onClick={onClose}
                >
                  View My Shelter
                </Button>
              )}

              {canSeeDashboard && !isDashboardPage && (
                <Button
                  component={Link}
                  to="/dashboard"
                  variant="contained"
                  color="inherit"
                  fullWidth
                  size="medium"
                  sx={drawerNavSearchLikeSx}
                  onClick={onClose}
                >
                  Dashboard
                </Button>
              )}

              {!isProfilePage && (
                <Button
                  component={Link}
                  to="/profile"
                  variant="contained"
                  color="inherit"
                  fullWidth
                  size="medium"
                  sx={drawerNavSearchLikeSx}
                  onClick={onClose}
                >
                  Update Profile
                </Button>
              )}

              {user?.role === "MANAGER" && user.shelter_id && (
                <>
                  <Button
                    component={Link}
                    to={`/shelters/${user.shelter_id}/needs`}
                    variant="contained"
                    color="inherit"
                    fullWidth
                    size="medium"
                    sx={drawerNavSearchLikeSx}
                    onClick={onClose}
                  >
                    View needs
                  </Button>
                  <Button
                    component={Link}
                    to={`/shelters/${user.shelter_id}/needs/new`}
                    variant="contained"
                    color="inherit"
                    fullWidth
                    size="medium"
                    sx={drawerNavSearchLikeSx}
                    onClick={onClose}
                  >
                    Create need
                  </Button>
                  <Button
                    component={Link}
                    to="/manager/contributors"
                    variant="contained"
                    color="inherit"
                    fullWidth
                    size="medium"
                    sx={drawerNavSearchLikeSx}
                    onClick={onClose}
                  >
                    Users
                  </Button>
                </>
              )}

              <Button
                variant="contained"
                color="inherit"
                fullWidth
                size="medium"
                sx={drawerNavSearchLikeSx}
                onClick={handleLogout}
              >
                Logout
              </Button>
            </>
          ) : (
            <>
              <Button
                component={Link}
                to="/login"
                variant="contained"
                color="inherit"
                fullWidth
                size="medium"
                sx={drawerNavSearchLikeSx}
                onClick={onClose}
              >
                Login
              </Button>
              <Button
                component={Link}
                to="/register"
                variant="contained"
                color="inherit"
                fullWidth
                size="medium"
                sx={drawerNavSearchLikeSx}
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
