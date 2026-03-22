import {
  Box,
  Typography,
  Chip,
  Divider,
  CircularProgress,
  Alert,
  Button,
  Paper,
  Stack,
} from "@mui/material";
import { useNavigate } from "react-router-dom";
import { useShelter } from "../hooks/useShelter";
import { useAuth } from "../context/AuthContext";
import HomeIcon from "@mui/icons-material/Home";
import LocationOnIcon from "@mui/icons-material/LocationOn";
import PhoneIcon from "@mui/icons-material/Phone";
import AccessTimeIcon from "@mui/icons-material/AccessTime";
import PeopleIcon from "@mui/icons-material/People";
import PetsIcon from "@mui/icons-material/Pets";
import AccessibleIcon from "@mui/icons-material/Accessible";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";

export default function ShelterDetailPage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const { shelter, loading, error } = useShelter(user?.id);
  console.log("shelterid", shelter?.id);
  console.log("user id", user?.id);

  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !shelter) {
    return (
      <Box sx={{ maxWidth: 600, mx: "auto", py: 6, px: 2 }}>
        <Alert severity="error">{error?.message ?? "Shelter not found"}</Alert>
        <Button
          startIcon={<ArrowBackIcon />}
          sx={{ mt: 2 }}
          onClick={() => navigate(-1)}
        >
          Go Back
        </Button>
      </Box>
    );
  }

  const isOpen = shelter.status === "OPEN";


  const handleEdit = () => {
    return navigate(`/shelters/${shelter.id}/edit`);
  };

  return (
    <Box sx={{ maxWidth: 700, mx: "auto", py: 6, px: 2 }}>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate(-1)}
        sx={{ mb: 2 }}
      >
        Back
      </Button>

      <Paper elevation={3} sx={{ borderRadius: 4, overflow: "hidden" }}>
        <Box
          sx={{
            bgcolor: isOpen ? "#e8f5e9" : "#fdecea",
            px: 4,
            py: 4,
            display: "flex",
            alignItems: "center",
            gap: 3,
          }}
        >
          <Box
            sx={{
              bgcolor: "white",
              borderRadius: "50%",
              p: 2,
              display: "flex",
              boxShadow: 2,
            }}
          >
            <HomeIcon
              sx={{
                fontSize: 48,
                color: isOpen ? "success.main" : "error.light",
              }}
            />
          </Box>
          <Box>
            <Typography variant="h4" fontWeight={800} lineHeight={1.2}>
              {shelter.name}
            </Typography>
            <Chip
              label={shelter.status}
              color={isOpen ? "success" : "error"}
              sx={{ fontWeight: 700, mt: 1 }}
            />
          </Box>
        </Box>

        <Box sx={{ px: 4, py: 3 }}>
          <Stack spacing={2.5}>
            <Box sx={{ display: "flex", gap: 2, alignItems: "flex-start" }}>
              <LocationOnIcon sx={{ color: "text.secondary", mt: 0.3 }} />
              <Box>
                <Typography
                  variant="body2"
                  color="text.secondary"
                  fontWeight={600}
                >
                  Address
                </Typography>
                <Typography variant="body1">
                  {shelter.address.street}, {shelter.address.city}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  ZIP: {shelter.address.zip_code}
                </Typography>
              </Box>
            </Box>

            <Divider />

            <Box sx={{ display: "flex", gap: 2, alignItems: "center" }}>
              <PhoneIcon sx={{ color: "text.secondary" }} />
              <Box>
                <Typography
                  variant="body2"
                  color="text.secondary"
                  fontWeight={600}
                >
                  Contact Phone
                </Typography>
                <Typography variant="body1">{shelter.contact_phone}</Typography>
              </Box>
            </Box>

            <Divider />

            <Box sx={{ display: "flex", gap: 2, alignItems: "center" }}>
              <AccessTimeIcon sx={{ color: "text.secondary" }} />
              <Box>
                <Typography
                  variant="body2"
                  color="text.secondary"
                  fontWeight={600}
                >
                  Opening Hours
                </Typography>
                <Typography variant="body1">{shelter.opening_hours}</Typography>
              </Box>
            </Box>

            <Divider />

            <Box sx={{ display: "flex", gap: 2, alignItems: "center" }}>
              <PeopleIcon sx={{ color: "text.secondary" }} />
              <Box>
                <Typography
                  variant="body2"
                  color="text.secondary"
                  fontWeight={600}
                >
                  Capacity
                </Typography>
                <Typography variant="body1">
                  {shelter.max_capacity} people
                </Typography>
              </Box>
            </Box>

            <Divider />

            <Box>
              <Typography
                variant="body2"
                color="text.secondary"
                fontWeight={600}
                sx={{ mb: 1 }}
              >
                Features
              </Typography>
              <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap" }}>
                <Chip
                  icon={<AccessibleIcon />}
                  label={
                    shelter.is_wheelchair_accessible
                      ? "Wheelchair Accessible"
                      : "Not Accessible"
                  }
                  color={
                    shelter.is_wheelchair_accessible ? "primary" : "default"
                  }
                  variant="outlined"
                />
                <Chip
                  icon={<PetsIcon />}
                  label={
                    shelter.pet_friendly ? "Pet Friendly" : "No Pets Allowed"
                  }
                  color={shelter.pet_friendly ? "primary" : "default"}
                  variant="outlined"
                />
              </Box>
            </Box>
            <Button variant="contained" color="primary" onClick={handleEdit}>
              Edit Shelter
            </Button>
          </Stack>
        </Box>
      </Paper>
    </Box>
  );
}
