import { createTheme } from "@mui/material/styles";

const menuItemLike = {
  fontWeight: 400,
  fontSize: "0.875rem",
  minHeight: 40,
  textTransform: "none" as const,
};

export const appTheme = createTheme({
  components: {
    MuiMenuItem: {
      styleOverrides: {
        root: {
          ...menuItemLike,
        },
      },
    },
    MuiMenu: {
      styleOverrides: {
        list: {
          paddingTop: 4,
          paddingBottom: 4,
        },
      },
    },
    MuiAutocomplete: {
      styleOverrides: {
        option: {
          ...menuItemLike,
        },
        listbox: {
          fontWeight: 400,
          fontSize: "0.875rem",
        },
      },
    },
  },
});
