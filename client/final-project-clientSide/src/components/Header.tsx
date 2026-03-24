import { Link, useLocation, useNavigate } from 'react-router-dom';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { AppBar, Toolbar, Typography, Button, Box, Chip } from "@mui/material";
import HomeWorkIcon from "@mui/icons-material/HomeWork";
import { useState } from "react";
import { useAuth } from "../context/AuthContext";

function AppLogo() {
  const [imgFailed, setImgFailed] = useState(false);

  if (!imgFailed) {
    return (
      <img
        src="/logo.png"
        alt="Shelter App"
        style={{ height: 36, width: "auto", objectFit: "contain" }}
        onError={() => setImgFailed(true)}
      />
    );
  }

  return (
    <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
      <HomeWorkIcon sx={{ color: "white" }} />
      <Typography variant="h6" fontWeight={700} color="white">
        Shelter App
      </Typography>
    </Box>
  );
}

export default function Header() {
  const { isLoggedIn, user, logout } = useAuth();
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const isProfilePage = pathname === '/profile';

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <AppBar position="static" color="primary" elevation={2}>
      <Toolbar sx={{ justifyContent: "space-between" }}>
        <AppLogo />

        <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
          <Button
            component={Link}
            to="/"
            color="inherit"
            sx={{ fontWeight: 600 }}
          >
            Home
          </Button>
          {isLoggedIn ? (
            <>
              <Chip
                label={`${user?.full_name} · ${user?.role}`}
                sx={{
                  color: "white",
                  borderColor: "rgba(255,255,255,0.5)",
                  bgcolor: "rgba(255,255,255,0.15)",
                }}
                variant="outlined"
                size="small"
              />

              {!isProfilePage && (
                <Button
                  component={Link}
                  to="/profile"
                  variant="outlined"
                  color="inherit"
                  sx={{ borderColor: 'rgba(255,255,255,0.5)' }}
                >
                  Update Profile
                </Button>
              )}

              {isProfilePage && (
                <Button
                  component={Link}
                  to="/dashboard"
                  color="inherit"
                  variant="outlined"
                  startIcon={<ArrowBackIcon />}
                  sx={{ borderColor: 'rgba(255,255,255,0.5)' }}
                >
                  Dashboard
                </Button>
              )}

              {user?.role === "MANAGER" && (
                <Button
                  component={Link}
                  to={`/shelters/${user?.shelter_id}`}
                  color="inherit"
                  variant="outlined"
                  sx={{ borderColor: "rgba(255,255,255,0.5)" }}
                >
                  View My Shelter
                </Button>
              )}
              <Button
                color="inherit"
                variant="outlined"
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
                sx={{ borderColor: "rgba(255,255,255,0.5)" }}
              >
                Login
              </Button>
              <Button
                component={Link}
                to="/register"
                variant="outlined"
                color="inherit"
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
      </Toolbar>
    </AppBar>
  );
}
