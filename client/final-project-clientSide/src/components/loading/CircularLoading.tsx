import { Box, CircularProgress } from "@mui/material";

export default function CircularLoading () {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", py: 10 }}>
        <CircularProgress />
      </Box>
    );    
}