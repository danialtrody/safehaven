import { FormControlLabel, Switch } from '@mui/material'

type PetFriendlyFilterProps = {
  value: boolean
  setIsPetFriendly: (value: boolean) => void
}

function PetFriendlyFilter({ value, setIsPetFriendly }: PetFriendlyFilterProps) {
  return (
    <FormControlLabel
      control={
        <Switch
          checked={value}
          onChange={(event) => setIsPetFriendly(event.target.checked)}
        />
      }
      label="Pet friendly only"
    />
  )
}

export default PetFriendlyFilter
