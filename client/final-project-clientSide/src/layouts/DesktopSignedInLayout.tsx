import { Box, Button, Paper, Stack, Toolbar } from "@mui/material";
import { Outlet, useLocation, useNavigate } from "react-router-dom";
import AppLogo from "../components/Header/AppLogo";
import HeaderUserToolbar from "../components/Header/HeaderUserToolbar";
import { desktopNavOutlinedOnPrimarySx } from "../components/Header/navButtonSx";
import DesktopSignedInNavRow from "./DesktopSignedInNavRow";
import { useAuth } from "../context/AuthContext";

export default function DesktopSignedInLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { pathname } = useLocation();

  if (!user) return null;

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  const isHome = pathname === "/";
  const isCitizenDashboard = pathname === "/dashboard" && user.role === "CITIZEN";
  /** Blue hero flush under toolbar (no grey strip): home + citizen dashboard */
  const flushHeroTop = isHome || isCitizenDashboard;
  /** Home page renders nav under the blue hero inside HomePage (lg). */
  const showNavInLayout =
    !isHome &&
    !(pathname === "/dashboard" && user.role === "MANAGER") &&
    !isCitizenDashboard;

  return (
    <Box
      sx={{
        display: "flex",
        flexDirection: "column",
        minHeight: "100dvh",
        bgcolor: "#f0f2f5",
        flex: 1,
      }}
    >
      <Paper component="header" elevation={2} square sx={{ bgcolor: "primary.main", color: "white" }}>
        <Toolbar
          variant="dense"
          sx={{
            minHeight: { xs: 48, md: 52 },
            justifyContent: "space-between",
            gap: 1.5,
            flexWrap: "wrap",
          }}
        >
          <AppLogo />
          <Stack
            direction="row"
            alignItems="center"
            spacing={1}
            sx={{ ml: "auto", flexShrink: 0 }}
          >
            <HeaderUserToolbar user={user} />
            <Button
              variant="contained"
              color="inherit"
              size="medium"
              sx={{ ...desktopNavOutlinedOnPrimarySx, flexShrink: 0 }}
              onClick={handleLogout}
            >
              Logout
            </Button>
          </Stack>
        </Toolbar>
      </Paper>

      <Box
        sx={{
          px: 0,
          py: flushHeroTop ? 0 : 2.5,
          flex: 1,
          display: "flex",
          flexDirection: "column",
          minHeight: 0,
        }}
      >
        {showNavInLayout && (
          <DesktopSignedInNavRow user={user} pathname={pathname} />
        )}

        <Box
          component="main"
          sx={{
            flex: 1,
            minWidth: 0,
            width: "100%",
            pb: 4,
            pt: flushHeroTop ? 0 : 2,
            bgcolor: flushHeroTop ? "transparent" : "grey.50",
          }}
        >
          <Outlet />
        </Box>
      </Box>
    </Box>
  );
}
