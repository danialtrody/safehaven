import { Box, Button } from "@mui/material";
import { Link } from "react-router-dom";
import { desktopNavOutlinedOnPageSx } from "../components/Header/navButtonSx";
import type { LoginResponse } from "../types";

type Props = {
  user: LoginResponse;
  pathname: string;
};

/** Same items as the top DesktopNav (no Home — logo goes to home; name/role in header toolbar). */
export default function DesktopSignedInNavRow({ user, pathname }: Props) {
  const isProfilePage = pathname === "/profile";
  const isDashboardPage = pathname === "/dashboard";
  const canSeeDashboard = user.role === "MANAGER" || user.role === "CITIZEN";

  return (
    <Box
      component="nav"
      aria-label="Account"
      sx={{
        display: "flex",
        flexWrap: "wrap",
        alignItems: "center",
        justifyContent: "center",
        gap: 1.5,
        width: "100%",
        pl: 0,
        pr: 0,
        mb: 2,
      }}
    >
      {canSeeDashboard && !isDashboardPage && (
        <Button
          component={Link}
          to="/dashboard"
          variant="contained"
          color="inherit"
          size="medium"
          sx={desktopNavOutlinedOnPageSx}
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
          sx={desktopNavOutlinedOnPageSx}
        >
          Update Profile
        </Button>
      )}

      {user.role === "MANAGER" && user.shelter_id && (
        <>
          <Button
            component={Link}
            to={`/shelters/${user.shelter_id}`}
            variant="contained"
            color="inherit"
            size="medium"
            sx={desktopNavOutlinedOnPageSx}
          >
            My Shelter
          </Button>
          <Button
            component={Link}
            to={`/shelters/${user.shelter_id}/needs`}
            variant="contained"
            color="inherit"
            size="medium"
            sx={desktopNavOutlinedOnPageSx}
          >
            View needs
          </Button>
          <Button
            component={Link}
            to={`/shelters/${user.shelter_id}/needs/new`}
            variant="contained"
            color="inherit"
            size="medium"
            sx={desktopNavOutlinedOnPageSx}
          >
            Create need
          </Button>
          <Button
            component={Link}
            to="/manager/contributors"
            variant="contained"
            color="inherit"
            size="medium"
            sx={desktopNavOutlinedOnPageSx}
          >
            Users
          </Button>
        </>
      )}
    </Box>
  );
}
