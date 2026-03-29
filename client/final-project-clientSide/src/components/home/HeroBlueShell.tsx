import type { ReactNode } from "react";
import { Box, Container } from "@mui/material";
import { alpha, useTheme } from "@mui/material/styles";
import GroupsIcon from "@mui/icons-material/Groups";
import HomeWorkIcon from "@mui/icons-material/HomeWork";
import VolunteerActivismIcon from "@mui/icons-material/VolunteerActivism";
import FavoriteIcon from "@mui/icons-material/Favorite";

function HeroWatermark({ children, sx }: { children: ReactNode; sx?: object }) {
  return (
    <Box
      sx={{
        position: "absolute",
        color: "white",
        opacity: 0.09,
        pointerEvents: "none",
        userSelect: "none",
        ...sx,
      }}
    >
      {children}
    </Box>
  );
}

type Props = {
  children: ReactNode;
  /** Less vertical padding + smaller watermarks on xs (citizen dashboard). */
  denseMobile?: boolean;
};

/** Shared blue gradient hero shell (home + citizen dashboard). */
export default function HeroBlueShell({ children, denseMobile = false }: Props) {
  const theme = useTheme();
  const primary = theme.palette.primary;

  return (
    <Box
      sx={{
        position: "relative",
        overflow: "hidden",
        background: `linear-gradient(155deg, ${primary.dark} 0%, ${primary.main} 48%, ${alpha(primary.light, 0.95)} 110%)`,
        color: "common.white",
        pt: denseMobile ? { xs: 2, sm: 3.5, md: 4 } : { xs: 3, sm: 3.5, md: 4 },
        pb: denseMobile ? { xs: 2.75, sm: 5, md: 5.5 } : { xs: 4.5, sm: 5, md: 5.5 },
        px: 2,
      }}
    >
      <HeroWatermark
        sx={{
          top: "8%",
          left: "-4%",
          fontSize: denseMobile ? { xs: 100, md: 200 } : { xs: 140, md: 200 },
        }}
      >
        <GroupsIcon sx={{ fontSize: "inherit" }} />
      </HeroWatermark>
      <HeroWatermark
        sx={{
          top: "18%",
          right: "-3%",
          fontSize: denseMobile ? { xs: 85, md: 180 } : { xs: 120, md: 180 },
        }}
      >
        <HomeWorkIcon sx={{ fontSize: "inherit" }} />
      </HeroWatermark>
      <HeroWatermark
        sx={{
          bottom: "12%",
          left: "6%",
          fontSize: denseMobile ? { xs: 72, md: 160 } : { xs: 100, md: 160 },
        }}
      >
        <VolunteerActivismIcon sx={{ fontSize: "inherit" }} />
      </HeroWatermark>
      <HeroWatermark
        sx={{
          bottom: "20%",
          right: "8%",
          fontSize: denseMobile ? { xs: 65, md: 140 } : { xs: 90, md: 140 },
        }}
      >
        <FavoriteIcon sx={{ fontSize: "inherit" }} />
      </HeroWatermark>

      <Container maxWidth="md" sx={{ position: "relative", zIndex: 1, textAlign: "center" }}>
        {children}
      </Container>
    </Box>
  );
}
