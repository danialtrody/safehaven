import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";

import { Box, CircularProgress } from "@mui/material";
import type { ShelterResponse } from "../types";
import ShelterCard from "./ShelterCard";
import ShelterModal from "./ShelterModal";
import { useAuth } from "../context/AuthContext";

interface Props {
  shelters: ShelterResponse[];
  hasMore?: boolean;
  onLoadMore?: () => void;
  loading?: boolean;
}

export default function SheltersList({ shelters, hasMore, onLoadMore, loading }: Props) {
  const [selectedShelter, setSelectedShelter] = useState<ShelterResponse | null>(null);
  const navigate = useNavigate();
  const { user } = useAuth();
  const isCitizen = user?.role === "CITIZEN";
  const sentinelRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!onLoadMore || !hasMore) return;
    const observer = new IntersectionObserver(
      (entries) => { if (entries[0].isIntersecting) onLoadMore(); },
      { threshold: 0.1 }
    );
    if (sentinelRef.current) observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [onLoadMore, hasMore]);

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
            onViewNeeds={isCitizen && !shelter.is_blocked ? () => navigate(`/shelters/${shelter.id}/needs`) : undefined}
            onViewMyPledges={isCitizen ? () => navigate(`/shelters/${shelter.id}/pledges`) : undefined}
          />
        ))}
      </Box>

      <div ref={sentinelRef} />

      {loading && (
        <Box sx={{ display: "flex", justifyContent: "center", py: 3 }}>
          <CircularProgress size={32} />
        </Box>
      )}

      <ShelterModal
        shelter={selectedShelter}
        onClose={() => setSelectedShelter(null)}
      />
    </>
  );
}
