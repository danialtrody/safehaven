import { Box, Button, Paper } from "@mui/material";
import { useNavigate, useParams } from "react-router-dom";
import { useShelter } from "../hooks/useShelters";
import { useAuth } from "../context/AuthContext";
import ShelterInfo from "../components/ShelterInfo";
import BackToDaDashboard from "../components/buttons/BackToDashboard";

import CircularLoading from "../components/loading/CircularLoading";
import ErrorMessage from "../components/errors/ErrorMessage";
import ShelterManagerStatus from "../components/shelter/ShelterManagerStatus"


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
      <BackToDaDashboard />

      <Paper elevation={3} sx={{ borderRadius: 4, overflow: "hidden" }}>
        <ShelterManagerStatus shelter={shelter} />

        <Box sx={{ px: 3, py: 2 }}>
          <ShelterInfo shelter={shelter} />
          <Box sx={{ display: "flex", flexWrap: "wrap", gap: 2, mt: 2 }}>
            <Button
              variant="outlined"
              color="primary"
              onClick={() => navigate(`/shelters/${shelter.id}/needs`)}
            >
              View needs
            </Button>
            <Button
              variant="contained"
              color="primary"
              onClick={() => navigate(`/shelters/${shelter.id}/edit`)}
            >
              Edit Shelter
            </Button>
            {user?.shelter_id && (
              <Button
                variant="outlined"
                color="secondary"
                onClick={() =>
                  navigate(`/manager/shelters/${user.shelter_id}/pledges`)
                }
              >
                Manage Pledges
              </Button>
            )}

          </Box>
        </Box>
      </Paper>
    </Box>
  );
}
