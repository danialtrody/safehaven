import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import type { Shelter } from "../../types/auth/types";
import { ShelterCard } from "./ShelterCard";

type Props = {
  filteredShelters: Shelter[];
};

export const ShelterList = ({ filteredShelters }: Props) => {
  if (filteredShelters.length === 0) {
    return (
      <Typography color="text.secondary" textAlign="center" mt={4}>
        No shelters found.
      </Typography>
    );
  }

  return (
    <Stack spacing={2}>
      {filteredShelters.map((shelter) => (
        <ShelterCard key={shelter.id} shelter={shelter} />
      ))}
    </Stack>
  );
};
