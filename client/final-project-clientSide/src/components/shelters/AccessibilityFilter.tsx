import { FormControlLabel, Switch } from "@mui/material"

type AccessibilityFilterProps = {
  value: boolean
  setIsAccessible: (value: boolean) => void
}

export const AccessibilityFilter = ({ value, setIsAccessible }: AccessibilityFilterProps) => {
  return (
    <FormControlLabel
      control={
        <Switch
          checked={value}
          onChange={(event) => setIsAccessible(event.target.checked)}
        />
      }
      label="Wheelchair accessible only"
    />
  )
}