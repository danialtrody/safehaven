import { Box, Button, Stack, Typography } from "@mui/material";
import { alpha, useTheme } from "@mui/material/styles";
import useMediaQuery from "@mui/material/useMediaQuery";
import FavoriteIcon from "@mui/icons-material/Favorite";
import VolunteerActivismIcon from "@mui/icons-material/VolunteerActivism";
import { Link } from "react-router-dom";
import HeroBlueShell from "../home/HeroBlueShell";
import { desktopNavSearchLikeSx } from "../Header/navButtonSx";

/**
 * Same visual shell as the home hero, with copy aimed at citizens (gratitude + next steps).
 */
export default function CitizenDashboardHero() {
  const theme = useTheme();
  const isSmUp = useMediaQuery(theme.breakpoints.up("sm"));

  return (
    <HeroBlueShell denseMobile>
      <Box
        component="h1"
        sx={{
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "center",
          columnGap: { xs: 1, sm: 1.25 },
          rowGap: { xs: 0.5, sm: 0.75 },
          mb: { xs: 1, sm: 1.25 },
          mx: "auto",
          fontSize: { xs: "1.2rem", sm: "1.75rem", md: "2rem" },
          lineHeight: 1.25,
          color: "common.white",
          textShadow: `0 2px 20px ${alpha("#000", 0.25)}`,
        }}
      >
        <Box sx={{ display: "flex", alignItems: "center", gap: { xs: 0.75, sm: 1 } }}>
          <VolunteerActivismIcon sx={{ fontSize: "1em", width: "1em", height: "1em", flexShrink: 0 }} />
          <Box component="span" sx={{ fontWeight: 800 }}>
            Thank you for giving back
          </Box>
        </Box>
        <Box
          component="span"
          sx={{
            fontWeight: 600,
            opacity: 0.95,
            maxWidth: 720,
            fontSize: { xs: "0.85em", sm: "0.9em" },
          }}
        >
          Your support strengthens shelters every day
        </Box>
      </Box>

      <Typography
        variant="body1"
        sx={{
          opacity: 0.92,
          maxWidth: 560,
          mx: "auto",
          mb: { xs: 1.25, sm: 2 },
          lineHeight: 1.5,
          fontSize: { xs: "0.75rem", sm: "0.9rem" },
        }}
      >
        We’re grateful you’re here. Whether you pledge items or simply explore needs, you help bridge the gap between
        donors and shelters—so families get what they need, faster. Keep going: your next contribution can change
        someone’s day.
      </Typography>

      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={{ xs: 1, sm: 1.5 }}
        justifyContent="center"
        alignItems="center"
        sx={{ px: { xs: 1, sm: 0 } }}
      >
        <Button
          component={Link}
          to="/"
          variant="contained"
          color="inherit"
          size="medium"
          sx={{
            ...desktopNavSearchLikeSx,
            width: { xs: "100%", sm: "auto" },
            minWidth: { sm: 220 },
          }}
        >
          Browse shelters
        </Button>
        {isSmUp && (
          <Button
            component={Link}
            to="/profile"
            variant="contained"
            color="inherit"
            size="medium"
            sx={{
              ...desktopNavSearchLikeSx,
              width: { xs: "100%", sm: "auto" },
              minWidth: { sm: 220 },
            }}
          >
            Update Profile
          </Button>
        )}
      </Stack>

      <Typography
        variant="caption"
        component="p"
        sx={{
          mt: { xs: 1.25, sm: 2 },
          opacity: 0.85,
          maxWidth: 480,
          mx: "auto",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 0.5,
          flexWrap: "wrap",
        }}
      >
        <FavoriteIcon sx={{ fontSize: 16, opacity: 0.9 }} />
        Shelters and families appreciate donors like you.
      </Typography>
    </HeroBlueShell>
  );
}
