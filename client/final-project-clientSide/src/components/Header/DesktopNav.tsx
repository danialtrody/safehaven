import { Box, Button, Typography } from "@mui/material";
import { Link } from "react-router-dom";
import type { LoginResponse } from "../../types";

interface DesktopNavProps {
  isLoggedIn: boolean;
  user: LoginResponse | null;
  handleLogout: () => void;
}

export default function DesktopNav({ isLoggedIn, user, handleLogout }: DesktopNavProps) {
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

          {user?.role === "MANAGER" && (
            <Button
              component={Link}
              to={`/shelters/${user?.shelter_id}`}
              color="inherit"
              variant="outlined"
              size="small"
              sx={{ borderColor: "rgba(255,255,255,0.5)" }}
            >
              My Shelter
            </Button>
          )}

          {user?.role === "CITIZEN" && (
            <Button
              component={Link}
              to="/my-pledges"
              color="inherit"
              variant="outlined"
              size="small"
              sx={{ borderColor: "rgba(255,255,255,0.5)" }}
            >
              My Pledges
            </Button>
          )}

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
