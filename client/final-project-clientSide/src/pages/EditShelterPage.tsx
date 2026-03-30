import {
  Alert,
  Box,
  Button,
  Checkbox,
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
import LocationPickerMap from "../components/LocationPickerMap";
import { zodResolver } from "@hookform/resolvers/zod";
import { useNavigate, useParams } from "react-router-dom";
import { shelterApi } from "../api/shelter";
import { useShelter } from "../hooks/useShelters";
import { shelterSchema, type ShelterFormData } from "../schemas/shelter.schema";
import CircularLoading from "../components/loading/CircularLoading";
import {
  OPENING_TIME_OPTIONS,
  formatOpeningHoursString,
  minutesSinceMidnight,
} from "../utils/openingHours";

const TIME_SELECT_MENU_PROPS = {
  MenuProps: {
    PaperProps: {
      sx: { maxHeight: 200 },
    },
  },
};

export default function EditShelterPage() {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const { shelter, loading, error } = useShelter(id);

  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [is247, setIs247] = useState(false);
  const [openTime, setOpenTime] = useState("08:00");
  const [closeTime, setCloseTime] = useState("20:00");
  const [timeError, setTimeError] = useState<string | null>(null);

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
      const oh = shelter.opening_hours ?? "";
      if (oh === "24/7") {
        setIs247(true);
      } else {
        const parts = oh.split(" - ");
        if (parts.length === 2) {
          setOpenTime(parts[0]);
          setCloseTime(parts[1]);
        }
      }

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
        opening_hours: oh,
      });
    }
  }, [shelter, reset]);

  const onSubmit = async (data: ShelterFormData) => {
    if (!shelter) return;

    if (!is247 && minutesSinceMidnight(closeTime) <= minutesSinceMidnight(openTime)) {
      setTimeError("Closing time must be after opening time");
      return;
    }
    setTimeError(null);

    setSubmitting(true);
    setSubmitError(null);
    try {
      const opening_hours = formatOpeningHoursString(is247, openTime, closeTime);
      const changedData: Partial<ShelterFormData> = Object.fromEntries(
        Object.keys(dirtyFields)
          .filter((key) => key !== "address")
          .map((key) => [key, data[key as keyof ShelterFormData]])
      );
      if (dirtyFields.address) {
        changedData.address = data.address;
      }
      changedData.opening_hours = opening_hours;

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
    return <CircularLoading />;
  }

  if (error || !shelter) {
    return (
      <Box sx={{ maxWidth: 600, mx: "auto", py: 6, px: 2 }}>
        <Alert severity="error">{error?.message ?? "Shelter not found"}</Alert>
      </Box>
    );
  }

  return (
    <Box sx={{ maxWidth: 700, mx: "auto", py: 6, px: 2 }}>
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

            <Controller
              name="latitude"
              control={control}
              render={({ field: latField }) => (
                <Controller
                  name="longitude"
                  control={control}
                  render={({ field: lngField }) => (
                    <LocationPickerMap
                      value={
                        latField.value != null && lngField.value != null
                          ? { lat: Number(latField.value), lng: Number(lngField.value) }
                          : null
                      }
                      onChange={({ lat, lng }) => {
                        latField.onChange(lat);
                        lngField.onChange(lng);
                      }}
                      error={
                        errors.latitude?.message ||
                        errors.longitude?.message
                      }
                    />
                  )}
                />
              )}
            />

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

            <Box>
              <Typography variant="body2" color="text.secondary" mb={0.5}>
                Opening Hours
              </Typography>
              <FormControlLabel
                control={
                  <Checkbox
                    checked={is247}
                    onChange={(e) => setIs247(e.target.checked)}
                  />
                }
                label="All Day"
              />
              {!is247 && (
                <Stack direction="row" spacing={2} mt={1}>
                  <TextField
                    select
                    label="Opens at"
                    value={openTime}
                    onChange={(e) => setOpenTime(e.target.value)}
                    fullWidth
                    SelectProps={TIME_SELECT_MENU_PROPS}
                  >
                    {OPENING_TIME_OPTIONS.map((t) => (
                      <MenuItem key={t} value={t}>{t}</MenuItem>
                    ))}
                  </TextField>
                  <TextField
                    select
                    label="Closes at"
                    value={closeTime}
                    onChange={(e) => setCloseTime(e.target.value)}
                    fullWidth
                    SelectProps={TIME_SELECT_MENU_PROPS}
                  >
                    {OPENING_TIME_OPTIONS.map((t) => (
                      <MenuItem key={t} value={t}>{t}</MenuItem>
                    ))}
                  </TextField>
                </Stack>
              )}
              {timeError && (
                <Typography variant="caption" color="error" mt={0.5}>
                  {timeError}
                </Typography>
              )}
            </Box>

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
