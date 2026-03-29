import { Box, Button } from "@mui/material";
import { Link } from "react-router-dom";
import {
  desktopNavOutlinedOnPrimarySx,
  desktopNavTextOnPrimarySx,
} from "./navButtonSx";
import type { LoginResponse } from "../../types";

interface DesktopNavProps {
  isLoggedIn: boolean;
  user: LoginResponse | null;
  pathname: string;
}

export default function DesktopNav({ isLoggedIn, user, pathname }: DesktopNavProps) {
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
      <Button
        component={Link}
        to="/"
        variant="contained"
        color="inherit"
        size="medium"
        sx={desktopNavTextOnPrimarySx}
      >
        Home
      </Button>

      {isLoggedIn ? (
        <>
          {canSeeDashboard && !isDashboardPage && (
            <Button
              component={Link}
              to="/dashboard"
              variant="contained"
              color="inherit"
              size="medium"
              sx={desktopNavOutlinedOnPrimarySx}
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
              size="medium"
              sx={desktopNavOutlinedOnPrimarySx}
            >
              Update Profile
            </Button>
          )}

          {user?.role === "MANAGER" && user.shelter_id && (
            <>
              <Button
                component={Link}
                to={`/shelters/${user.shelter_id}`}
                variant="contained"
                color="inherit"
                size="medium"
                sx={desktopNavOutlinedOnPrimarySx}
              >
                My Shelter
              </Button>
              <Button
                component={Link}
                to={`/shelters/${user.shelter_id}/needs`}
                variant="contained"
                color="inherit"
                size="medium"
                sx={desktopNavOutlinedOnPrimarySx}
              >
                View needs
              </Button>
              <Button
                component={Link}
                to={`/shelters/${user.shelter_id}/needs/new`}
                variant="contained"
                color="inherit"
                size="medium"
                sx={desktopNavOutlinedOnPrimarySx}
              >
                Create need
              </Button>
              <Button
                component={Link}
                to="/manager/contributors"
                variant="contained"
                color="inherit"
                size="medium"
                sx={desktopNavOutlinedOnPrimarySx}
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
        </>
      ) : (
        <>
          <Button
            component={Link}
            to="/login"
            variant="contained"
            color="inherit"
            size="medium"
            sx={desktopNavOutlinedOnPrimarySx}
          >
            Login
          </Button>
          <Button
            component={Link}
            to="/register"
            variant="contained"
            color="inherit"
            size="medium"
            sx={desktopNavTextOnPrimarySx}
          >
            Register
          </Button>
        </>
      )}
    </Box>
  );
}
