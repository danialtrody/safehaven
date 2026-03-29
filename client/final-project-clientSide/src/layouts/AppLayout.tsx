import { Box, useMediaQuery, useTheme } from "@mui/material";
import { Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Header from "../components/Header";
import DesktopSignedInLayout from "./DesktopSignedInLayout";

export default function AppLayout() {
  const { isLoggedIn, user } = useAuth();
  const { pathname } = useLocation();
  const theme = useTheme();
  const isLgUp = useMediaQuery(theme.breakpoints.up("lg"));
  const citizenDashboard = pathname === "/dashboard" && user?.role === "CITIZEN";

  if (isLgUp && isLoggedIn) {
    return <DesktopSignedInLayout />;
  }

  return (
    <>
      <Header />
      <Box
        component="main"
        sx={{
          flex: 1,
          bgcolor: citizenDashboard ? "transparent" : "grey.50",
        }}
      >
        <Outlet />
      </Box>
    </>
  );
}
