import FormControl from "@mui/material/FormControl";
import InputLabel from "@mui/material/InputLabel";
import MenuItem from "@mui/material/MenuItem";
import Select from "@mui/material/Select";
import type { StatusFilterType } from "../../pages/SheltersPage";

type StatusFilterProps = {
  statusFilter: StatusFilterType;
  setStatusFilter: (value: StatusFilterType) => void;
};

export const StatusFilter = ({ statusFilter, setStatusFilter }: StatusFilterProps) => {
  return (
    <FormControl size="small" sx={{ minWidth: 180 }}>
      <InputLabel>Status</InputLabel>
      <Select
        value={statusFilter}
        label="Status"
        onChange={(e) => setStatusFilter(e.target.value as StatusFilterType)}
      >
        <MenuItem value="ALL">All</MenuItem>
        <MenuItem value="OPEN_AVAILABLE">Open (Available)</MenuItem>
        <MenuItem value="OPEN_FULL">Open (Full)</MenuItem>
        <MenuItem value="CLOSED">Closed</MenuItem>
      </Select>
    </FormControl>
  );
};
