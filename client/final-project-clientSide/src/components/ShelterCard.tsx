import {
  Box,
  Card,
  CardContent,
  Typography,
  Chip,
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
          height: { xs: 64, sm: 78, md: 92, lg: 100 },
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
            fontSize: { xs: 30, sm: 34, md: 40, lg: 44 },
            color: isOpen ? "success.main" : "error.light",
          }}
        />
      </Box>

      <CardContent
        sx={{
          flexGrow: 1,
          display: "flex",
          flexDirection: "column",
          gap: { xs: 0.75, md: 1, lg: 1.25 },
          p: { xs: 1.25, sm: 1.25, md: 1.75, lg: 2 },
          "&:last-child": { pb: { xs: 1.25, md: 1.75, lg: 2 } },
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
            lineHeight={1.25}
            sx={{ fontSize: { xs: "0.9rem", sm: "0.95rem", md: "1.05rem", lg: "1.1rem" } }}
          >
            {shelter.name}
          </Typography>
          <Chip
            label={shelter.status}
            size="small"
            color={isOpen ? "success" : "error"}
            sx={{
              flexShrink: 0,
              fontWeight: 600,
              fontSize: { xs: "0.7rem", lg: "0.75rem" },
              height: { xs: 22, lg: 24 },
            }}
          />
        </Box>

        <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
          <LocationOnIcon sx={{ fontSize: { xs: 14, lg: 16 }, color: "text.secondary" }} />
          <Typography variant="caption" color="text.secondary" sx={{ fontSize: { lg: "0.85rem" } }}>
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
          <PeopleIcon sx={{ fontSize: { xs: 15, lg: 17 }, color: "text.secondary" }} />
          <Typography variant="caption" color="text.secondary" sx={{ fontSize: { lg: "0.85rem" } }}>
            Capacity:
          </Typography>
          <Typography variant="caption" fontWeight={700} sx={{ fontSize: { lg: "0.85rem" } }}>
            {shelter.max_capacity}
          </Typography>
        </Box>

        <Button
          variant="outlined"
          color="primary"
          size="small"
          endIcon={<ArrowForwardIcon sx={{ fontSize: { lg: 18 } }} />}
          fullWidth
          sx={{
            mt: "auto",
            fontSize: { xs: "0.75rem", md: "0.8rem", lg: "0.85rem" },
            py: { xs: 0.6, md: 0.75, lg: 0.85 },
            minHeight: { md: 36, lg: 40 },
          }}
          onClick={onViewDetails}
        >
          View Details
        </Button>

        {onViewNeeds && (
          <Button
            variant="outlined"
            color="primary"
            size="small"
            fullWidth
            sx={{
              fontSize: { xs: "0.75rem", md: "0.8rem", lg: "0.85rem" },
              py: { xs: 0.6, md: 0.75, lg: 0.85 },
              minHeight: { md: 36, lg: 40 },
            }}
            onClick={onViewNeeds}
          >
            View Needs
          </Button>
        )}

        {onViewMyPledges && (
          <Button
            variant="outlined"
            color="primary"
            size="small"
            fullWidth
            sx={{
              fontSize: { xs: "0.75rem", md: "0.8rem", lg: "0.85rem" },
              py: { xs: 0.6, md: 0.75, lg: 0.85 },
              minHeight: { md: 36, lg: 40 },
            }}
            onClick={onViewMyPledges}
          >
            My Pledges
          </Button>
        )}

      </CardContent>
    </Card>
  );
}
