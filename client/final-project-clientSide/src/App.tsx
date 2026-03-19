import { BrowserRouter, Routes, Route, Link } from "react-router-dom";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { MyShelterPage } from "./pages/MyShelterPage";
import { ProfilePage } from "./pages/ProfilePage";
import { AuthProvider } from "./context/AuthContext";
import { AllShelters } from "./pages/SheltersPage";
import { useAuth } from "./context/AuthContext";
import AppBar from "@mui/material/AppBar";
import Toolbar from "@mui/material/Toolbar";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import Box from "@mui/material/Box";

const HeaderNav = () => {
  const { isAuthenticated, logout, user } = useAuth();

  return (
    <AppBar position="static">
      <Toolbar sx={{ gap: 1 }}>
        <Typography variant="h6" sx={{ flexGrow: 1, fontWeight: 700 }}>
          SafeHaven
        </Typography>
        <Button color="inherit" component={Link} to="/">
          All Shelters
        </Button>
        {!isAuthenticated ? (
          <>
            <Button color="inherit" component={Link} to="/login">
              Login
            </Button>
            <Button
              variant="outlined"
              color="inherit"
              component={Link}
              to="/register"
            >
              Register
            </Button>
          </>
        ) : (
          <>
            <Button color="inherit" component={Link} to="/profile">
              Profile
            </Button>
            {user?.role === "MANAGER" && (
              <Button color="inherit" component={Link} to="/my-shelter">
                My Shelter
              </Button>
            )}
            <Button variant="outlined" color="inherit" onClick={logout}>
              Logout
            </Button>
          </>
        )}
      </Toolbar>
    </AppBar>
  );
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Box sx={{ display: "flex", flexDirection: "column", minHeight: "100vh" }}>
          <HeaderNav />
          <Box sx={{ flex: 1, maxWidth: 1200, width: "100%", mx: "auto", px: 2, py: 3 }}>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/my-shelter" element={<MyShelterPage />} />
              <Route path="/profile" element={<ProfilePage />} />
              <Route path="/" element={<AllShelters />} />
            </Routes>
          </Box>
        </Box>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
