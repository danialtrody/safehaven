import { useNavigate } from "react-router-dom";
import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import type { User } from "../types/auth/types";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Checkbox from "@mui/material/Checkbox";
import Divider from "@mui/material/Divider";
import FormControl from "@mui/material/FormControl";
import FormControlLabel from "@mui/material/FormControlLabel";
import InputLabel from "@mui/material/InputLabel";
import MenuItem from "@mui/material/MenuItem";
import Paper from "@mui/material/Paper";
import Select from "@mui/material/Select";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";

export const RegisterPage = () => {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [role, setRole] = useState<"CITIZEN" | "MANAGER">("CITIZEN");

  const [form, setForm] = useState({
    full_name: "",
    phone_number: "",
    password: "",
  });

  const [shelter, setShelter] = useState({
    name: "",
    address: { street: "", city: "", zip_code: "" },
    latitude: 0,
    longitude: 0,
    max_capacity: 0,
    contact_phone: "",
    opening_hours: "",
    is_wheelchair_accessible: false,
    pet_friendly: false,
  });

  const handleSubmit = async () => {
    let user: User;

    if (role === "CITIZEN") {
      user = await register({ ...form, role: "CITIZEN" });
    } else {
      user = await register({
        ...form,
        role: "MANAGER",
        shelter: { ...shelter, status: "OPEN_AVAILABLE" },
      });
    }

    if (user.role === "MANAGER") navigate("/my-shelter");
    else navigate("/");
  };

  return (
    <Box sx={{ display: "flex", justifyContent: "center", mt: 6 }}>
      <Paper elevation={3} sx={{ p: 4, width: "100%", maxWidth: 500 }}>
        <Typography variant="h5" fontWeight={700} mb={3} textAlign="center">
          Register
        </Typography>

        <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
          <FormControl fullWidth>
            <InputLabel>Role</InputLabel>
            <Select
              value={role}
              label="Role"
              onChange={(e) => setRole(e.target.value as "CITIZEN" | "MANAGER")}
            >
              <MenuItem value="CITIZEN">Citizen</MenuItem>
              <MenuItem value="MANAGER">Manager</MenuItem>
            </Select>
          </FormControl>

          <TextField
            label="Full Name"
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            fullWidth
          />
          <TextField
            label="Phone"
            value={form.phone_number}
            onChange={(e) => setForm({ ...form, phone_number: e.target.value })}
            fullWidth
          />
          <TextField
            label="Password"
            type="password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            fullWidth
          />

          {role === "MANAGER" && (
            <>
              <Divider sx={{ my: 1 }}>Shelter Info</Divider>

              <TextField
                label="Shelter Name"
                onChange={(e) => setShelter({ ...shelter, name: e.target.value })}
                fullWidth
              />
              <TextField
                label="Street"
                onChange={(e) =>
                  setShelter({ ...shelter, address: { ...shelter.address, street: e.target.value } })
                }
                fullWidth
              />
              <TextField
                label="City"
                onChange={(e) =>
                  setShelter({ ...shelter, address: { ...shelter.address, city: e.target.value } })
                }
                fullWidth
              />
              <TextField
                label="Zip Code"
                onChange={(e) =>
                  setShelter({ ...shelter, address: { ...shelter.address, zip_code: e.target.value } })
                }
                fullWidth
              />
              <TextField
                label="Capacity"
                type="number"
                onChange={(e) =>
                  setShelter({ ...shelter, max_capacity: Number(e.target.value) })
                }
                fullWidth
              />

              <FormControlLabel
                control={
                  <Checkbox
                    checked={shelter.is_wheelchair_accessible}
                    onChange={(e) =>
                      setShelter({ ...shelter, is_wheelchair_accessible: e.target.checked })
                    }
                  />
                }
                label="Wheelchair Accessible"
              />
              <FormControlLabel
                control={
                  <Checkbox
                    checked={shelter.pet_friendly}
                    onChange={(e) =>
                      setShelter({ ...shelter, pet_friendly: e.target.checked })
                    }
                  />
                }
                label="Pet Friendly"
              />
            </>
          )}

          <Button variant="contained" size="large" onClick={handleSubmit} fullWidth>
            Register
          </Button>
        </Box>
      </Paper>
    </Box>
  );
};
