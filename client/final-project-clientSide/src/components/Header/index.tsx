import { AppBar, Box, Button, IconButton, Stack, Toolbar } from "@mui/material";
import { useTheme } from "@mui/material/styles";
import useMediaQuery from "@mui/material/useMediaQuery";
import { useLocation, useNavigate } from "react-router-dom";
import MenuIcon from "@mui/icons-material/Menu";
import { useState } from "react";
import { useAuth } from "../../context/AuthContext";
import AppLogo from "./AppLogo";
import DesktopNav from "./DesktopNav";
import HeaderUserToolbar from "./HeaderUserToolbar";
import MobileDrawer from "./MobileDrawer";
import { desktopNavOutlinedOnPrimarySx } from "./navButtonSx";

export default function Header() {
  const theme = useTheme();
  const isXs = useMediaQuery(theme.breakpoints.down("sm"));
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
        <Toolbar sx={{ justifyContent: "space-between", gap: 1, flexWrap: "nowrap", minHeight: { xs: 48, sm: 56 } }}>
          <AppLogo />

          <Stack
            direction="row"
            alignItems="center"
            spacing={1}
            sx={{ ml: "auto", minWidth: 0, flex: 1, justifyContent: "flex-end" }}
          >
            <DesktopNav isLoggedIn={isLoggedIn} user={user} pathname={pathname} />
            {isLoggedIn && user && (
              <Box
                sx={{
                  display:
                    user.role === "CITIZEN" && isXs ? "none" : "flex",
                }}
              >
                <HeaderUserToolbar user={user} compact={isXs} />
              </Box>
            )}
            {isLoggedIn && user?.role === "CITIZEN" && (
              <Button
                variant="contained"
                color="inherit"
                size={isXs ? "small" : "medium"}
                sx={{
                  ...desktopNavOutlinedOnPrimarySx,
                  flexShrink: 0,
                  display: { xs: "none", sm: "inline-flex" },
                  ...(isXs && { px: 1.5, py: 0.5, minHeight: 32, fontSize: "0.75rem" }),
                }}
                onClick={handleLogout}
              >
                Logout
              </Button>
            )}
            <IconButton
              color="inherit"
              onClick={() => setMobileOpen(true)}
              sx={{ display: { xs: "flex", sm: "none" }, flexShrink: 0 }}
              aria-label="Open menu"
            >
              <MenuIcon />
            </IconButton>
          </Stack>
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
