import { useEffect, useRef, useState } from "react";
import { Box, Button, InputAdornment, Stack, TextField, Typography } from "@mui/material";
import { alpha, useTheme } from "@mui/material/styles";
import useMediaQuery from "@mui/material/useMediaQuery";
import HomeWorkIcon from "@mui/icons-material/HomeWork";
import SearchIcon from "@mui/icons-material/Search";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";
import { desktopNavSearchLikeSx } from "../Header/navButtonSx";
import HeroBlueShell from "./HeroBlueShell";

type Props = {
  search: string;
  onSearchChange: (value: string) => void;
};

export default function HomeHeroSection({ search, onSearchChange }: Props) {
  const theme = useTheme();
  const isSmUp = useMediaQuery(theme.breakpoints.up("sm"));
  const { isLoggedIn, user } = useAuth();
  const { pathname } = useLocation();
  const isCitizen = user?.role === "CITIZEN";
  const isDashboardPage = pathname === "/dashboard";
  const isProfilePage = pathname === "/profile";
  const [searchOpen, setSearchOpen] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!searchOpen) return;
    inputRef.current?.focus({ preventScroll: true });
  }, [searchOpen]);

  const openSearch = () => setSearchOpen(true);

  return (
    <HeroBlueShell>
      <Box
        component="h1"
        sx={{
          display: "flex",
          flexWrap: "wrap",
          alignItems: "center",
          justifyContent: "center",
          columnGap: { xs: 1, sm: 1.25 },
          rowGap: 0.75,
          mb: 1.25,
          mx: "auto",
          fontSize: { xs: "1.45rem", sm: "1.75rem", md: "2rem" },
          lineHeight: 1.25,
          color: "common.white",
          textShadow: `0 2px 20px ${alpha("#000", 0.25)}`,
        }}
      >
        <Box sx={{ display: "flex", alignItems: "center", gap: { xs: 0.75, sm: 1 } }}>
          <HomeWorkIcon sx={{ fontSize: "1em", width: "1em", height: "1em", flexShrink: 0 }} />
          <Box component="span" sx={{ fontWeight: 800 }}>
            Safe Haven
          </Box>
        </Box>
        <Box component="span" sx={{ fontWeight: 600, opacity: 0.95, maxWidth: 720 }}>
          Connecting needs and help in real time
        </Box>
      </Box>
      <Typography
        variant="body1"
        sx={{
          opacity: 0.92,
          maxWidth: 560,
          mx: "auto",
          mb: 2,
          lineHeight: 1.55,
          fontSize: { xs: "0.82rem", sm: "0.9rem" },
        }}
      >
        A smart system for finding available shelters, managing needs, and connecting donors directly with shelter
        managers—in one place.
      </Typography>

      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={1.5}
        justifyContent="center"
        alignItems="center"
        sx={{ px: { xs: 1, sm: 0 } }}
      >
        {!searchOpen ? (
          <Button
            variant="contained"
            color="inherit"
            size="medium"
            onClick={openSearch}
            sx={{
              ...desktopNavSearchLikeSx,
              width: { xs: "100%", sm: "auto" },
              minWidth: { sm: 260 },
            }}
          >
            Search for a shelter
          </Button>
        ) : (
          <TextField
            inputRef={inputRef}
            fullWidth
            size="small"
            placeholder="Search by name, city, or facilities…"
            value={search}
            onChange={(e) => onSearchChange(e.target.value)}
            slotProps={{
              input: {
                "aria-label": "Search shelters",
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon sx={{ color: "primary.main", fontSize: 22 }} />
                  </InputAdornment>
                ),
                sx: {
                  bgcolor: "common.white",
                  borderRadius: 3,
                  py: 0.75,
                  fontSize: "1rem",
                  fontWeight: 500,
                },
              },
            }}
            sx={{
              maxWidth: { sm: 420 },
              width: { xs: "100%", sm: 420 },
              "& .MuiOutlinedInput-root": {
                borderRadius: 3,
                boxShadow: `0 8px 24px ${alpha("#000", 0.2)}`,
              },
            }}
          />
        )}
        {isCitizen && !isDashboardPage && isSmUp && (
          <Button
            component={Link}
            to="/dashboard"
            variant="contained"
            color="inherit"
            size="medium"
            sx={{
              ...desktopNavSearchLikeSx,
              width: { xs: "100%", sm: "auto" },
              minWidth: { sm: 140 },
            }}
          >
            Dashboard
          </Button>
        )}
        {isCitizen && !isProfilePage && isSmUp && (
          <Button
            component={Link}
            to="/profile"
            variant="contained"
            color="inherit"
            size="medium"
            sx={{
              ...desktopNavSearchLikeSx,
              width: { xs: "100%", sm: "auto" },
              minWidth: { sm: 160 },
            }}
          >
            Update Profile
          </Button>
        )}
        {!isLoggedIn && (
          <Button
            component={Link}
            to="/login"
            variant="contained"
            size="medium"
            sx={{
              bgcolor: alpha("#000", 0.35),
              color: "common.white",
              fontWeight: 700,
              textTransform: "none",
              px: 2.5,
              py: 0.875,
              borderRadius: 3,
              border: `1px solid ${alpha("#fff", 0.35)}`,
              boxShadow: `0 8px 24px ${alpha("#000", 0.15)}`,
              "&:hover": { bgcolor: alpha("#000", 0.5) },
              width: { xs: "100%", sm: "auto" },
            }}
          >
            I want to donate or help
          </Button>
        )}
      </Stack>
    </HeroBlueShell>
  );
}
