import { AccessibilityFilter } from "../components/shelters/AccessibilityFilter";
import PetFriendlyFilter from "../components/shelters/PetFriendlyFilter";
import { SearchBar } from "../components/shelters/SearchBar";
import { sheltersData } from "../data/FakeData";
import { useDebounce } from "../hooks/useDebounce";
import type { Shelter, ShelterStatus } from "../types/auth/types";
import { useMemo, useState } from "react";
import { ShelterList } from "../components/shelters/ShelterList";
import { StatusFilter } from "../components/shelters/StatusFilter";
import Box from "@mui/material/Box";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";

export type StatusFilterType = "ALL" | ShelterStatus;

export const AllShelters = () => {
  const [citySearch, setCitySearch] = useState("");
  const [isAccessible, setIsAccessible] = useState(false);
  const [isPetFriendly, setIsPetFriendly] = useState(false);
  const [statusFilter, setStatusFilter] = useState<StatusFilterType>("ALL");

  const debouncedSearch = useDebounce(citySearch, 1000);
  const shelters: Shelter[] = sheltersData;

  const filteredShelters = useMemo(() => {
    return shelters.filter((shelter) => {
      const matchesCity = shelter.address.city
        .toLowerCase()
        .includes(debouncedSearch.toLowerCase());
      const matchesAccessibility = !isAccessible || shelter.is_wheelchair_accessible;
      const matchesPet = !isPetFriendly || shelter.pet_friendly;
      const matchesStatus = statusFilter === "ALL" || shelter.status === statusFilter;
      return matchesCity && matchesAccessibility && matchesPet && matchesStatus;
    });
  }, [shelters, debouncedSearch, isAccessible, isPetFriendly, statusFilter]);

  return (
    <Box>
      <Typography variant="h5" fontWeight={700} mb={3}>
        Shelters
      </Typography>

      <Stack
        direction={{ xs: "column", sm: "row" }}
        spacing={2}
        alignItems={{ sm: "center" }}
        flexWrap="wrap"
        mb={3}
      >
        <StatusFilter statusFilter={statusFilter} setStatusFilter={setStatusFilter} />
        <AccessibilityFilter value={isAccessible} setIsAccessible={setIsAccessible} />
        <PetFriendlyFilter value={isPetFriendly} setIsPetFriendly={setIsPetFriendly} />
      </Stack>

      <Box mb={3}>
        <SearchBar citySearch={citySearch} setCitySearch={setCitySearch} />
      </Box>

      <ShelterList filteredShelters={filteredShelters} />
    </Box>
  );
};
