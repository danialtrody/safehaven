import {
  Alert,
  Box,
  Button,
  CircularProgress,
  FormControlLabel,
  MenuItem,
  Paper,
  Stack,
  Switch,
  TextField,
  Typography,
} from "@mui/material";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { shelterApi } from "../api/shelter";
import { useShelter } from "../hooks/useShelter";
import type { CreateShelterRequest, ShelterStatus } from "../types";

export default function EditShelterPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { shelter, loading, error } = useShelter(id);

  const [form, setForm] = useState<CreateShelterRequest | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    if (shelter) {
      setForm({
        name: shelter.name,
        address: { ...shelter.address },
        latitude: shelter.latitude,
        longitude: shelter.longitude,
        max_capacity: shelter.max_capacity,
        status: shelter.status,
        is_wheelchair_accessible: shelter.is_wheelchair_accessible,
        contact_phone: shelter.contact_phone,
        pet_friendly: shelter.pet_friendly,
        opening_hours: shelter.opening_hours,
      });
    }
  }, [shelter]);

  const handleChange = (field: keyof CreateShelterRequest, value: unknown) => {
    setForm((prev) => (prev ? { ...prev, [field]: value } : prev));
  };

  const handleAddressChange = (
    field: keyof CreateShelterRequest["address"],
    value: string
  ) => {
    setForm((prev) =>
      prev ? { ...prev, address: { ...prev.address, [field]: value } } : prev
    );
  };

  const onSubmit = async (e: { preventDefault(): void }) => {
    e.preventDefault();
    if (!form || !shelter) return;
    setSubmitting(true);
    setSubmitError(null);
    setSuccess(false);
    try {
      await shelterApi.update(shelter.id, form);
      setSuccess(true);
      setTimeout(() => navigate(`/dashboard`), 1500);
    } catch (err: any){
      const message = err?.response?.data?.message || "Failed to update shelter.";
      setSubmitError(message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", py: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error || !shelter || !form) {
    return (
      <Box sx={{ maxWidth: 600, mx: "auto", py: 6, px: 2 }}>
        <Alert severity="error">{error?.message ?? "Shelter not found"}</Alert>
        <Button sx={{ mt: 2 }} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 700, mx: "auto", py: 6, px: 2 }}>
      <Button sx={{ mb: 2 }} onClick={() => navigate(-1)}>
        Back
      </Button>

      <Paper elevation={3} sx={{ borderRadius: 4, p: 4 }}>
        <Typography variant="h5" fontWeight={700} mb={3}>
          Edit Shelter
        </Typography>

        <Box component="form" onSubmit={onSubmit}>
          <Stack spacing={2.5}>
            <TextField
              label="Name"
              value={form.name}
              onChange={(e) => handleChange("name", e.target.value)}
              required
              fullWidth
            />

            <TextField
              label="Street"
              value={form.address.street}
              onChange={(e) => handleAddressChange("street", e.target.value)}
              required
              fullWidth
            />

            <Stack direction="row" spacing={2}>
              <TextField
                label="City"
                value={form.address.city}
                onChange={(e) => handleAddressChange("city", e.target.value)}
                required
                fullWidth
              />
              <TextField
                label="ZIP Code"
                value={form.address.zip_code}
                onChange={(e) =>
                  handleAddressChange("zip_code", e.target.value)
                }
                required
                fullWidth
              />
            </Stack>

            <Stack direction="row" spacing={2}>
              <TextField
                label="Latitude"
                type="number"
                value={form.latitude}
                onChange={(e) =>
                  handleChange("latitude", Number(e.target.value))
                }
                required
                fullWidth
              />
              <TextField
                label="Longitude"
                type="number"
                value={form.longitude}
                onChange={(e) =>
                  handleChange("longitude", Number(e.target.value))
                }
                required
                fullWidth
              />
            </Stack>

            <Stack direction="row" spacing={2}>
              <TextField
                label="Max Capacity"
                type="number"
                value={form.max_capacity}
                onChange={(e) =>
                  handleChange("max_capacity", Number(e.target.value))
                }
                required
                fullWidth
              />
              <TextField
                select
                label="Status"
                value={form.status}
                onChange={(e) =>
                  handleChange("status", e.target.value as ShelterStatus)
                }
                required
                fullWidth
              >
                <MenuItem value="OPEN">Open</MenuItem>
                <MenuItem value="CLOSED">Closed</MenuItem>
                <MenuItem value="FULL">Full</MenuItem>
              </TextField>
            </Stack>

            <TextField
              label="Contact Phone"
              value={form.contact_phone}
              onChange={(e) => handleChange("contact_phone", e.target.value)}
              required
              fullWidth
            />

            <TextField
              label="Opening Hours"
              value={form.opening_hours}
              onChange={(e) => handleChange("opening_hours", e.target.value)}
              required
              fullWidth
            />

            <Stack direction="row" spacing={4}>
              <FormControlLabel
                control={
                  <Switch
                    checked={form.is_wheelchair_accessible}
                    onChange={(e) =>
                      handleChange("is_wheelchair_accessible", e.target.checked)
                    }
                  />
                }
                label="Wheelchair Accessible"
              />
              <FormControlLabel
                control={
                  <Switch
                    checked={form.pet_friendly}
                    onChange={(e) =>
                      handleChange("pet_friendly", e.target.checked)
                    }
                  />
                }
                label="Pet Friendly"
              />
            </Stack>

            {submitError && <Alert severity="error">{submitError}</Alert>}
            {success && (
              <Alert severity="success">Shelter updated successfully!</Alert>
            )}

            <Button
              type="submit"
              variant="contained"
              size="large"
              disabled={submitting}
            >
              {submitting ? <CircularProgress size={22} /> : "Save Changes"}
            </Button>
          </Stack>
        </Box>
      </Paper>
    </Box>
  );
}
