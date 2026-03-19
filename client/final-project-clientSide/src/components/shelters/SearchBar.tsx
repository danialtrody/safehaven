import { TextField } from "@mui/material";
type Props = {
    citySearch: string
    setCitySearch: (value: string) => void
}    
export const SearchBar = ({ citySearch, setCitySearch }: Props) => {

  return (
    <TextField
      label="Search by city"
      placeholder="e.g. Tel Aviv"
      variant="outlined"
      value={citySearch}
      onChange={(event) => setCitySearch(event.target.value)}
      fullWidth
    />
  )
    
}
