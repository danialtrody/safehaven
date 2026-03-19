import {
  Box,
  Card,
  CardContent,
  Chip,
  Divider,
  Stack,
  Typography,
} from "@mui/material";
import type { Shelter, ShelterStatus } from "../../types/auth/types";
import PetsRounded from "@mui/icons-material/PetsRounded";
import AccessibleRounded from "@mui/icons-material/AccessibleRounded";
import ScheduleRounded from "@mui/icons-material/ScheduleRounded";
import PhoneRounded from "@mui/icons-material/PhoneRounded";
import GroupsRounded from "@mui/icons-material/GroupsRounded";
import type { ReactNode } from "react";

type Props = {
  shelter: Shelter;
};

const statusLabels: Record<ShelterStatus, string> = {
  OPEN_AVAILABLE: "Open - Available",
  OPEN_FULL: "Open - Full",
  CLOSED: "Closed",
};

const statusColor: Record<ShelterStatus, "success" | "warning" | "error"> = {
  OPEN_AVAILABLE: "success",
  OPEN_FULL: "warning",
  CLOSED: "error",
};

export const ShelterCard = ({ shelter }: Props) => {
  return (
    <Card elevation={3} sx={{ borderRadius: 3 }}>
      <CardContent>
        <Stack spacing={2}>
          <Stack
            direction={{ xs: "column", sm: "row" }}
            justifyContent="space-between"
            alignItems={{ xs: "flex-start", sm: "center" }}
            spacing={1}
          >
            <Box>
              <Typography variant="h6" fontWeight={700}>
                {shelter.name}
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {shelter.address.street}, {shelter.address.city} (
                {shelter.address.zip_code})
              </Typography>
            </Box>
            <Chip
              label={statusLabels[shelter.status]}
              color={statusColor[shelter.status]}
              variant="outlined"
            />
          </Stack>

          <Divider />

          <Stack
            direction={{ xs: "column", sm: "row" }}
            spacing={2}
            flexWrap="wrap"
          >
            <InfoRow
              icon={<GroupsRounded fontSize="small" />}
              label="Max capacity"
              value={`${shelter.max_capacity} people`}
            />
            <InfoRow
              icon={<PhoneRounded fontSize="small" />}
              label="Phone"
              value={shelter.contact_phone}
            />
            <InfoRow
              icon={<ScheduleRounded fontSize="small" />}
              label="Opening hours"
              value={shelter.opening_hours}
            />
          </Stack>

          <Stack direction="row" spacing={1} flexWrap="wrap">
            <Chip
              icon={<AccessibleRounded />}
              label={
                shelter.is_wheelchair_accessible
                  ? "Wheelchair accessible"
                  : "Limited accessibility"
              }
              variant="outlined"
              color={shelter.is_wheelchair_accessible ? "success" : "default"}
            />
            <Chip
              icon={<PetsRounded />}
              label={shelter.pet_friendly ? "Pet friendly" : "No pets allowed"}
              variant="outlined"
              color={shelter.pet_friendly ? "success" : "default"}
            />
          </Stack>
        </Stack>
      </CardContent>
    </Card>
  );
};
type InfoRowProps = {
  icon: ReactNode;
  label: string;
  value: string;
};
function InfoRow({ icon, label, value }: InfoRowProps) {
  return (
    <Stack direction="row" spacing={1} alignItems="center" minWidth={200}>
      <Box color="text.secondary">{icon}</Box>
      <Box>
        <Typography variant="caption" color="text.secondary" display="block">
          {label}
        </Typography>
        <Typography variant="body2" fontWeight={600}>
          {value}
        </Typography>
      </Box>
    </Stack>
  );
}
