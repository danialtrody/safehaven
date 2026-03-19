import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { getShelterById, updateShelter } from "../services/authService";
import type { Shelter } from "../types/auth/types";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Checkbox from "@mui/material/Checkbox";
import Chip from "@mui/material/Chip";
import Divider from "@mui/material/Divider";
import FormControl from "@mui/material/FormControl";
import FormControlLabel from "@mui/material/FormControlLabel";
import InputLabel from "@mui/material/InputLabel";
import MenuItem from "@mui/material/MenuItem";
import Paper from "@mui/material/Paper";
import Select from "@mui/material/Select";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";

const statusColor: Record<string, "success" | "warning" | "error"> = {
  OPEN_AVAILABLE: "success",
  OPEN_FULL: "warning",
  CLOSED: "error",
};

const statusLabel: Record<string, string> = {
  OPEN_AVAILABLE: "Open - Available",
  OPEN_FULL: "Open - Full",
  CLOSED: "Closed",
};

export const MyShelterPage = () => {
  const { user } = useAuth();
  const [shelter, setShelter] = useState<Shelter | null>(null);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState<Partial<Shelter>>({});

  useEffect(() => {
    if (user?.shelter_id) {
      getShelterById(user.shelter_id).then((s) => {
        setShelter(s);
        setForm(s);
      });
    }
  }, [user]);

  if (user?.role !== "MANAGER") return <Typography>Manager access required.</Typography>;
  if (!shelter) return <Typography>Loading...</Typography>;

  const handleSave = async () => {
    const updated = await updateShelter(shelter.id, form);
    setShelter(updated);
    setEditing(false);
  };

  if (!editing) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", mt: 4 }}>
        <Paper elevation={3} sx={{ p: 4, width: "100%", maxWidth: 560 }}>
          <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
            <Typography variant="h5" fontWeight={700}>
              {shelter.name}
            </Typography>
            <Chip
              label={statusLabel[shelter.status]}
              color={statusColor[shelter.status]}
              variant="outlined"
            />
          </Stack>

          <Divider sx={{ mb: 2 }} />

          <Stack spacing={1}>
            <Typography><strong>City:</strong> {shelter.address.city}</Typography>
            <Typography><strong>Street:</strong> {shelter.address.street}</Typography>
            <Typography><strong>Zip:</strong> {shelter.address.zip_code}</Typography>
            <Typography><strong>Capacity:</strong> {shelter.max_capacity}</Typography>
            <Typography><strong>Contact Phone:</strong> {shelter.contact_phone}</Typography>
            <Typography><strong>Opening Hours:</strong> {shelter.opening_hours}</Typography>
            <Typography><strong>Wheelchair:</strong> {shelter.is_wheelchair_accessible ? "Yes" : "No"}</Typography>
            <Typography><strong>Pet Friendly:</strong> {shelter.pet_friendly ? "Yes" : "No"}</Typography>
          </Stack>

          <Button variant="contained" sx={{ mt: 3 }} onClick={() => setEditing(true)} fullWidth>
            Edit
          </Button>
        </Paper>
      </Box>
    );
  }

  return (
    <Box sx={{ display: "flex", justifyContent: "center", mt: 4 }}>
      <Paper elevation={3} sx={{ p: 4, width: "100%", maxWidth: 560 }}>
        <Typography variant="h5" fontWeight={700} mb={3}>
          Edit Shelter
        </Typography>

        <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
          <TextField
            label="Name"
            value={form.name || ""}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            fullWidth
          />
          <TextField
            label="Street"
            value={form.address?.street || ""}
            onChange={(e) =>
              setForm({ ...form, address: { ...form.address!, street: e.target.value } })
            }
            fullWidth
          />
          <TextField
            label="City"
            value={form.address?.city || ""}
            onChange={(e) =>
              setForm({ ...form, address: { ...form.address!, city: e.target.value } })
            }
            fullWidth
          />
          <TextField
            label="Zip Code"
            value={form.address?.zip_code || ""}
            onChange={(e) =>
              setForm({ ...form, address: { ...form.address!, zip_code: e.target.value } })
            }
            fullWidth
          />
          <TextField
            label="Capacity"
            type="number"
            value={form.max_capacity || 0}
            onChange={(e) => setForm({ ...form, max_capacity: Number(e.target.value) })}
            fullWidth
          />
          <TextField
            label="Contact Phone"
            value={form.contact_phone || ""}
            onChange={(e) => setForm({ ...form, contact_phone: e.target.value })}
            fullWidth
          />
          <TextField
            label="Opening Hours"
            value={form.opening_hours || ""}
            onChange={(e) => setForm({ ...form, opening_hours: e.target.value })}
            fullWidth
          />

          <FormControl fullWidth>
            <InputLabel>Status</InputLabel>
            <Select
              value={form.status || "OPEN_AVAILABLE"}
              label="Status"
              onChange={(e) => setForm({ ...form, status: e.target.value as Shelter["status"] })}
            >
              <MenuItem value="OPEN_AVAILABLE">Open - Available</MenuItem>
              <MenuItem value="OPEN_FULL">Open - Full</MenuItem>
              <MenuItem value="CLOSED">Closed</MenuItem>
            </Select>
          </FormControl>

          <FormControlLabel
            control={
              <Checkbox
                checked={form.is_wheelchair_accessible || false}
                onChange={(e) => setForm({ ...form, is_wheelchair_accessible: e.target.checked })}
              />
            }
            label="Wheelchair Accessible"
          />
          <FormControlLabel
            control={
              <Checkbox
                checked={form.pet_friendly || false}
                onChange={(e) => setForm({ ...form, pet_friendly: e.target.checked })}
              />
            }
            label="Pet Friendly"
          />

          <Stack direction="row" spacing={2}>
            <Button variant="contained" onClick={handleSave} fullWidth>
              Save
            </Button>
            <Button variant="outlined" onClick={() => setEditing(false)} fullWidth>
              Cancel
            </Button>
          </Stack>
        </Box>
      </Paper>
    </Box>
  );
};
