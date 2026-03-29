import { Box, Button, Typography } from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import { Link } from "react-router-dom";
import type { LoginResponse } from "../../types";

interface DesktopNavProps {
  isLoggedIn: boolean;
  user: LoginResponse | null;
  pathname: string;
  handleLogout: () => void;
}

export default function DesktopNav({ isLoggedIn, user, pathname, handleLogout }: DesktopNavProps) {
  const isProfilePage = pathname === "/profile";
  const isDashboardPage = pathname === "/dashboard";
  const canSeeDashboard = user?.role === "MANAGER" || user?.role === "CITIZEN";
  return (
    <Box
      sx={{
        display: { xs: "none", sm: "flex" },
        alignItems: "center",
        gap: 1.5,
        ml: "auto",
      }}
    >
      <Button component={Link} to="/" color="inherit" sx={{ fontWeight: 600 }}>
        Home
      </Button>

      {isLoggedIn ? (
        <>
          <Box
            sx={{
              display: "flex",
              alignItems: "center",
              gap: 1,
              bgcolor: "rgba(255,255,255,0.15)",
              px: 1.5,
              py: 0.5,
              borderRadius: 1,
            }}
          >
            <Box>
              <Typography
                variant="body2"
                fontWeight={700}
                color="white"
                sx={{ lineHeight: 1.2 }}
              >
                {user?.full_name}
              </Typography>
              <Typography
                variant="caption"
                color="rgba(255,255,255,0.8)"
                sx={{ lineHeight: 1.2 }}
              >
                {user?.role}
              </Typography>
            </Box>
          </Box>

          {canSeeDashboard && !isDashboardPage && (
            <Button
              component={Link}
              to="/dashboard"
              color="inherit"
              variant="outlined"
              size="small"
              startIcon={isProfilePage ? <ArrowBackIcon /> : undefined}
              sx={{ borderColor: "rgba(255,255,255,0.5)" }}
            >
              Dashboard
            </Button>
          )}

          {!isProfilePage && (
            <Button
              component={Link}
              to="/profile"
              color="inherit"
              variant="outlined"
              size="small"
              sx={{ borderColor: "rgba(255,255,255,0.5)" }}
            >
              Update Profile
            </Button>
          )}

          {user?.role === "MANAGER" && user.shelter_id && (
            <>
              <Button
                component={Link}
                to={`/shelters/${user.shelter_id}`}
                color="inherit"
                variant="outlined"
                size="small"
                sx={{ borderColor: "rgba(255,255,255,0.5)" }}
              >
                My Shelter
              </Button>
              <Button
                component={Link}
                to={`/shelters/${user.shelter_id}/needs`}
                color="inherit"
                variant="outlined"
                size="small"
                sx={{ borderColor: "rgba(255,255,255,0.5)" }}
              >
                View needs
              </Button>
              <Button
                component={Link}
                to={`/shelters/${user.shelter_id}/needs/new`}
                color="inherit"
                variant="outlined"
                size="small"
                sx={{ borderColor: "rgba(255,255,255,0.5)", fontWeight: 600 }}
              >
                Create need
              </Button>
              <Button
                component={Link}
                to="/manager/contributors"
                color="inherit"
                variant="outlined"
                size="small"
                sx={{ borderColor: "rgba(255,255,255,0.5)" }}
              >
                Users
              </Button>
            </>
          )}

          {/* {user?.role === "CITIZEN" && (
            <Button
              component={Link}
              to="/shelters/:shelterId/pledges"
              color="inherit"
              variant="outlined"
              size="small"
              sx={{ borderColor: "rgba(255,255,255,0.5)" }}
            >
              My Pledges
            </Button>
          )} */}

          <Button
            color="inherit"
            variant="outlined"
            size="small"
            sx={{ borderColor: "rgba(255,255,255,0.5)" }}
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
            variant="outlined"
            color="inherit"
            size="small"
            sx={{ borderColor: "rgba(255,255,255,0.5)" }}
          >
            Login
          </Button>
          <Button
            component={Link}
            to="/register"
            variant="outlined"
            color="inherit"
            size="small"
            sx={{
              borderColor: "rgba(255,255,255,0.5)",
              bgcolor: "success.main",
            }}
          >
            Register
          </Button>
        </>
      )}
    </Box>
  );
}
