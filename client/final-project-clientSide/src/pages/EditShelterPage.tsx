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
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useNavigate, useParams } from "react-router-dom";
import { shelterApi } from "../api/shelter";
import { useShelter } from "../hooks/useShelter";
import { shelterSchema, type ShelterFormData } from "../schemas/shelter.schema";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";

export default function EditShelterPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { shelter, loading, error } = useShelter(id);

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    control,
    reset,
    formState: { errors, dirtyFields },
  } = useForm<ShelterFormData>({
    resolver: zodResolver(shelterSchema) as any,
  });

  useEffect(() => {
    if (shelter) {
      reset({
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
  }, [shelter, reset]);

  const onSubmit = async (data: ShelterFormData) => {
    if (!shelter) return;
    setSubmitting(true);
    setSubmitError(null);
    try {
      const changedData: Partial<ShelterFormData> = Object.fromEntries(
        Object.keys(dirtyFields)
          .filter((key) => key !== "address")
          .map((key) => [key, data[key as keyof ShelterFormData]])
      );
      if (dirtyFields.address) {
        changedData.address = data.address;
      }
      await shelterApi.update(shelter.id, changedData);
      navigate(`/shelters/${shelter.id}`);
    } catch (err: any) {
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

  if (error || !shelter) {
    return (
      <Box sx={{ maxWidth: 600, mx: "auto", py: 6, px: 2 }}>
        <Alert severity="error">{error?.message ?? "Shelter not found"}</Alert>
        <Button startIcon={<ArrowBackIcon />} sx={{ mt: 2 }} onClick={() => navigate(-1)}>
          Go Back
        </Button>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 700, mx: "auto", py: 6, px: 2 }}>
      <Button startIcon={<ArrowBackIcon />} sx={{ mb: 2 }} onClick={() => navigate(-1)}>
        Back
      </Button>

      <Paper elevation={3} sx={{ borderRadius: 4, p: 4 }}>
        <Typography variant="h5" fontWeight={700} mb={3}>
          Edit Shelter
        </Typography>

        <Box component="form" onSubmit={handleSubmit(onSubmit)}>
          <Stack spacing={2.5}>
            <TextField
              label="Name"
              {...register("name")}
              error={!!errors.name}
              helperText={errors.name?.message}
              fullWidth
            />

            <TextField
              label="Street"
              {...register("address.street")}
              error={!!errors.address?.street}
              helperText={errors.address?.street?.message}
              fullWidth
            />

            <Stack direction="row" spacing={2}>
              <TextField
                label="City"
                {...register("address.city")}
                error={!!errors.address?.city}
                helperText={errors.address?.city?.message}
                fullWidth
              />
              <TextField
                label="ZIP Code"
                {...register("address.zip_code")}
                error={!!errors.address?.zip_code}
                helperText={errors.address?.zip_code?.message}
                fullWidth
              />
            </Stack>

            <Stack direction="row" spacing={2}>
              <TextField
                label="Latitude"
                type="number"
                {...register("latitude")}
                error={!!errors.latitude}
                helperText={errors.latitude?.message}
                fullWidth
              />
              <TextField
                label="Longitude"
                type="number"
                {...register("longitude")}
                error={!!errors.longitude}
                helperText={errors.longitude?.message}
                fullWidth
              />
            </Stack>

            <Stack direction="row" spacing={2}>
              <TextField
                label="Max Capacity"
                type="number"
                {...register("max_capacity")}
                error={!!errors.max_capacity}
                helperText={errors.max_capacity?.message}
                fullWidth
              />
              <TextField
                select
                label="Status"
                defaultValue={shelter.status}
                {...register("status")}
                error={!!errors.status}
                helperText={errors.status?.message}
                fullWidth
              >
                <MenuItem value="OPEN">Open</MenuItem>
                <MenuItem value="CLOSED">Closed</MenuItem>
                <MenuItem value="FULL">Full</MenuItem>
              </TextField>
            </Stack>

            <TextField
              label="Contact Phone"
              {...register("contact_phone")}
              error={!!errors.contact_phone}
              helperText={errors.contact_phone?.message}
              fullWidth
            />

            <TextField
              label="Opening Hours"
              {...register("opening_hours")}
              error={!!errors.opening_hours}
              helperText={errors.opening_hours?.message}
              fullWidth
            />

            <Stack direction="row" spacing={4}>
              <Controller
                name="is_wheelchair_accessible"
                control={control}
                render={({ field }) => (
                  <FormControlLabel
                    control={<Switch {...field} checked={!!field.value} />}
                    label="Wheelchair Accessible"
                  />
                )}
              />
              <Controller
                name="pet_friendly"
                control={control}
                render={({ field }) => (
                  <FormControlLabel
                    control={<Switch {...field} checked={!!field.value} />}
                    label="Pet Friendly"
                  />
                )}
              />
            </Stack>

            {submitError && <Alert severity="error">{submitError}</Alert>}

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
