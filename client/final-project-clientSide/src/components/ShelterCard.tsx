import {
  Box,
  Card,
  CardContent,
  Typography,
  Chip,
  Divider,
  Button,
} from "@mui/material";
import ArrowForwardIcon from "@mui/icons-material/ArrowForward";
import HomeIcon from "@mui/icons-material/Home";
import LocationOnIcon from "@mui/icons-material/LocationOn";
import PetsIcon from "@mui/icons-material/Pets";
import AccessibleIcon from "@mui/icons-material/Accessible";
import PeopleIcon from "@mui/icons-material/People";
import BlockIcon from "@mui/icons-material/Block";
import type { ShelterResponse } from "../types";

interface Props {
  shelter: ShelterResponse;
  onViewDetails: () => void;
  onViewNeeds?: () => void;
  onViewMyPledges?: () => void;
}

export default function ShelterCard({ shelter, onViewDetails, onViewNeeds, onViewMyPledges }: Props) {
  const isOpen = shelter.status === "OPEN";

  return (
    <Card
      sx={{
        display: "flex",
        flexDirection: "column",
        height: "100%",
        borderRadius: 3,
        "&:hover": {
          boxShadow: { xs: 2, md: 6 },
          transform: { xs: "none", md: "translateY(-4px)" },
        },
        transition: "all 0.3s",
      }}
    >
      <Box
        sx={{
          height: { xs: 60, sm: 70, md: 80 },
          bgcolor: isOpen ? "#e8f5e9" : "#fdecea",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          borderBottom: "1px solid",
          borderColor: "divider",
        }}
      >
        <HomeIcon
          sx={{
            fontSize: { xs: 28, sm: 32, md: 36 },
            color: isOpen ? "success.main" : "error.light",
          }}
        />
      </Box>

      <CardContent
        sx={{
          flexGrow: 1,
          display: "flex",
          flexDirection: "column",
          gap: 0.75,
          p: { xs: 1, md: 1.5 },
          "&:last-child": { pb: { xs: 1, md: 1.5 } },
        }}
      >
        <Box
          sx={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-start",
            gap: 0.5,
          }}
        >
          <Typography
            variant="body1"
            fontWeight={700}
            lineHeight={1.2}
            sx={{ fontSize: { xs: "0.875rem", md: "1rem" } }}
          >
            {shelter.name}
          </Typography>
          <Chip
            label={shelter.status}
            size="small"
            color={isOpen ? "success" : "error"}
            sx={{ flexShrink: 0, fontWeight: 600, fontSize: "0.7rem", height: 20 }}
          />
        </Box>

        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
          <LocationOnIcon sx={{ fontSize: 13, color: "text.secondary" }} />
          <Typography variant="caption" color="text.secondary">
            {shelter.address && typeof shelter.address === "object"
              ? shelter.address.city
              : "Unknown location"}
          </Typography>
        </Box>

        <Box sx={{ display: "flex", gap: 0.5, flexWrap: "wrap" }}>
          {shelter.is_wheelchair_accessible && (
            <Chip
              icon={<AccessibleIcon />}
              label="Accessible"
              size="small"
              variant="outlined"
              color="primary"
              sx={{ fontSize: "0.65rem", height: 20 }}
            />
          )}
          {shelter.pet_friendly && (
            <Chip
              icon={<PetsIcon />}
              label="Pet Friendly"
              size="small"
              variant="outlined"
              color="primary"
              sx={{ fontSize: "0.65rem", height: 20 }}
            />
          )}
          {shelter.is_blocked && (
            <Chip
              icon={<BlockIcon />}
              label="You are blocked"
              size="small"
              color="error"
              sx={{ fontSize: "0.65rem", height: 20 }}
            />
          )}
        </Box>

        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5, mt: "auto" }}>
          <PeopleIcon sx={{ fontSize: 14, color: "text.secondary" }} />
          <Typography variant="caption" color="text.secondary">
            Capacity:
          </Typography>
          <Typography variant="caption" fontWeight={700}>
            {shelter.max_capacity}
          </Typography>
        </Box>

        <Button
          variant="contained"
          size="small"
          endIcon={<ArrowForwardIcon />}
          fullWidth
          sx={{ mt: "auto", fontSize: "0.75rem", py: 0.5 }}
          onClick={onViewDetails}
        >
          View Details
        </Button>

        {onViewNeeds && (
          <Button
            variant="outlined"
            size="small"
            fullWidth
            sx={{ fontSize: "0.75rem", py: 0.5 }}
            onClick={onViewNeeds}
          >
            View Needs
          </Button>
        )}

        {onViewMyPledges && (
          <Button
            variant="outlined"
            size="small"
            fullWidth
            sx={{ fontSize: "0.75rem", py: 0.5 }}
            onClick={onViewMyPledges}
          >
            My Pledges
          </Button>
        )}

      </CardContent>
    </Card>
  );
}
