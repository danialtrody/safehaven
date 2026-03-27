import { useState } from "react";
import { useNavigate } from "react-router-dom";


import { Box } from "@mui/material";
import type { ShelterResponse } from "../types";
import ShelterCard from "./ShelterCard";
import ShelterModal from "./ShelterModal";
import { useAuth } from "../context/AuthContext";

interface Props {
  shelters: ShelterResponse[];
}

export default function SheltersList({ shelters }: Props) {
  const [selectedShelter, setSelectedShelter] = useState<ShelterResponse | null>(null);
  const navigate = useNavigate();
  const { user } = useAuth();
  const isCitizen = user?.role === "CITIZEN";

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
            onViewNeeds={isCitizen ? () => navigate(`/shelters/${shelter.id}/needs`) : undefined}
            onViewMyPledges={isCitizen ? () => navigate(`/shelters/${shelter.id}/pledges`) : undefined}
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
