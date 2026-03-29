import { Box, Button, Paper, Stack } from "@mui/material";
import { useNavigate, useParams } from "react-router-dom";
import { useShelter } from "../hooks/useShelters";
import { useAuth } from "../context/AuthContext";
import ShelterInfo from "../components/ShelterInfo";

import CircularLoading from "../components/loading/CircularLoading";
import ErrorMessage from "../components/errors/ErrorMessage";
import ShelterManagerStatus from "../components/shelter/ShelterManagerStatus";

const shelterActionBtnSx = {
  fontSize: "0.75rem",
  textTransform: "none" as const,
  py: 0.5,
  minHeight: 28,
};

export default function ShelterDetailPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { shelter, loading, error } = useShelter(id);

  const { user } = useAuth();

  if (loading) {
    return <CircularLoading />;
  }

  if (error || !shelter) {
    return <ErrorMessage error={error ?? null} />;
  }
  return (
    <Box sx={{ maxWidth: 700, mx: "auto", py: 2, px: 2 }}>
      <Paper elevation={3} sx={{ borderRadius: 4, overflow: "hidden" }}>
        <ShelterManagerStatus shelter={shelter} />

        <Box sx={{ px: 3, py: 2 }}>
          <ShelterInfo shelter={shelter} />
          <Stack
            direction="row"
            flexWrap="wrap"
            spacing={1}
            useFlexGap
            sx={{ mt: 2, alignItems: "center" }}
          >
            <Button
              size="small"
              variant="outlined"
              color="primary"
              sx={shelterActionBtnSx}
              onClick={() => navigate(`/shelters/${shelter.id}/needs`)}
            >
              View needs
            </Button>
            <Button
              size="small"
              variant="outlined"
              color="primary"
              sx={shelterActionBtnSx}
              onClick={() => navigate(`/shelters/${shelter.id}/edit`)}
            >
              Edit Shelter
            </Button>
            {user?.shelter_id && (
              <Button
                size="small"
                variant="outlined"
                color="primary"
                sx={shelterActionBtnSx}
                onClick={() =>
                  navigate(`/manager/shelters/${user.shelter_id}/pledges`)
                }
              >
                Manage Pledges
              </Button>
            )}
          </Stack>
        </Box>
      </Paper>
    </Box>
  );
}
