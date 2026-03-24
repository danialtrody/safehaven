import { useState } from "react";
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
import type { ShelterResponse } from "../types";
import HomeIcon from "@mui/icons-material/Home";
import LocationOnIcon from "@mui/icons-material/LocationOn";
import PetsIcon from "@mui/icons-material/Pets";
import AccessibleIcon from "@mui/icons-material/Accessible";
import PeopleIcon from "@mui/icons-material/People";
import ShelterModal from "./ShelterModal";

interface Props {
  shelters: ShelterResponse[];
}

export default function SheltersList({ shelters }: Props) {
  const [selectedShelter, setSelectedShelter] =
    useState<ShelterResponse | null>(null);

  if (shelters.length === 0) {
    return <Typography>No shelters available</Typography>;
  }

  return (
    <>
      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", sm: "1fr 1fr", md: "1fr 1fr 1fr" },
          gap: 2,
          mt: 2,
        }}
      >
        {shelters.map((shelter) => (
          <Card
            key={shelter.id}
            sx={{
              display: "flex",
              flexDirection: "column",
              height: "100%",
              borderRadius: 3,
              "&:hover": {
                boxShadow: 6,
                transform: "translateY(-4px)",
              },
              transition: "all 0.3s",
            }}
          >
            <Box
              sx={{
                height: 140,
                bgcolor: shelter.status === "OPEN" ? "#e8f5e9" : "#fdecea",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                borderBottom: "1px solid",
                borderColor: "divider",
              }}
            >
              <HomeIcon
                sx={{
                  fontSize: 64,
                  color:
                    shelter.status === "OPEN" ? "success.main" : "error.light",
                }}
              />
            </Box>

            <CardContent
              sx={{
                flexGrow: 1,
                display: "flex",
                flexDirection: "column",
                gap: 1.5,
              }}
            >
              <Box
                sx={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "flex-start",
                  gap: 1,
                }}
              >
                <Typography variant="h6" fontWeight={700} lineHeight={1.2}>
                  {shelter.name}
                </Typography>
                <Chip
                  label={shelter.status}
                  size="small"
                  color={shelter.status === "OPEN" ? "success" : "error"}
                  sx={{ flexShrink: 0, fontWeight: 600 }}
                />
              </Box>

              <Box sx={{ display: "flex", alignItems: "center", gap: 0.5 }}>
                <LocationOnIcon
                  sx={{ fontSize: 16, color: "text.secondary" }}
                />
                <Typography variant="body2" color="text.secondary">
                  {shelter.address && typeof shelter.address === "object"
                    ? shelter.address.city
                    : "Unknown location"}
                </Typography>
              </Box>

              <Divider />

              <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap" }}>
                {shelter.is_wheelchair_accessible && (
                  <Chip
                    icon={<AccessibleIcon />}
                    label="Accessible"
                    size="small"
                    variant="outlined"
                    color="primary"
                  />
                )}
                {shelter.pet_friendly && (
                  <Chip
                    icon={<PetsIcon />}
                    label="Pet Friendly"
                    size="small"
                    variant="outlined"
                    color="primary"
                  />
                )}
              </Box>

              <Box
                sx={{
                  display: "flex",
                  alignItems: "center",
                  gap: 1,
                  mt: "auto",
                }}
              >
                <PeopleIcon sx={{ fontSize: 20, color: "text.secondary" }} />
                <Typography variant="body2" color="text.secondary">
                  Capacity:
                </Typography>
                <Typography variant="body2" fontWeight={700}>
                  {shelter.max_capacity}
                </Typography>
              </Box>

              <Button
                variant="contained"
                size="small"
                endIcon={<ArrowForwardIcon />}
                fullWidth
                sx={{ mt: 1 }}
                onClick={() => setSelectedShelter(shelter)}
              >
                View Details
              </Button>
            </CardContent>
          </Card>
        ))}
      </Box>

      <ShelterModal
        shelter={selectedShelter}
        onClose={() => setSelectedShelter(null)}
      />
    </>
  );
}
