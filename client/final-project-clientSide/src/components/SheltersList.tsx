import { useState } from "react";
import { Box, Typography } from "@mui/material";
import type { ShelterResponse } from "../types";
import ShelterCard from "./ShelterCard";
import ShelterModal from "./ShelterModal";

interface Props {
  shelters: ShelterResponse[];
}

export default function SheltersList({ shelters }: Props) {
  const [selectedShelter, setSelectedShelter] = useState<ShelterResponse | null>(null);

  return (
    <>
      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", sm: "1fr 1fr", md: "1fr 1fr 1fr" },
          gap: { xs: 2, md: 3 },
          mt: 2,
        }}
      >
        {shelters.map((shelter) => (
          <ShelterCard
            key={shelter.id}
            shelter={shelter}
            onViewDetails={() => setSelectedShelter(shelter)}
          />
        ))}
      </Box>

      <ShelterModal
        shelter={selectedShelter}
        onClose={() => setSelectedShelter(null)}
      />
    </>
  );
}
