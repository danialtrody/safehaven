import { AppBar, Box, IconButton, Toolbar, Typography } from "@mui/material";
import { useLocation, useNavigate } from "react-router-dom";
import MenuIcon from "@mui/icons-material/Menu";
import FiberManualRecordIcon from "@mui/icons-material/FiberManualRecord";
import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import AppLogo from "./AppLogo";
import DesktopNav from "./DesktopNav";
import MobileDrawer from "./MobileDrawer";

export default function Header() {
  const { isLoggedIn, user, logout } = useAuth();
  const navigate = useNavigate();
  const { pathname } = useLocation();
  const [mobileOpen, setMobileOpen] = useState(false);

  const handleLogout = () => {
    logout();
    navigate("/");
    setMobileOpen(false);
  };

  return (
    <>
      <AppBar position="sticky" color="primary" elevation={2} sx={{ zIndex: 1100 }}>
        <Toolbar sx={{ justifyContent: "space-between", gap: 2 }}>
          <AppLogo />

          <DesktopNav
            isLoggedIn={isLoggedIn}
            user={user}
            pathname={pathname}
            handleLogout={handleLogout}
          />

          {/* Mobile - Status Indicator */}
          {isLoggedIn && (
            <Box
              sx={{
                display: { xs: "flex", sm: "none" },
                alignItems: "center",
                gap: 0.5,
              }}
            >
              <FiberManualRecordIcon sx={{ fontSize: 10, color: "success.light" }} />
              <Typography variant="caption" sx={{ color: "white", fontSize: "0.7rem" }}>
                Online
              </Typography>
            </Box>
          )}

          {/* Mobile Hamburger */}
          <IconButton
            color="inherit"
            onClick={() => setMobileOpen(true)}
            sx={{ display: { xs: "flex", sm: "none" } }}
          >
            <MenuIcon />
          </IconButton>
        </Toolbar>
      </AppBar>

      <MobileDrawer
        open={mobileOpen}
        onClose={() => setMobileOpen(false)}
        isLoggedIn={isLoggedIn}
        user={user}
        pathname={pathname}
        handleLogout={handleLogout}
      />
    </>
  );
}
