import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { useEffect } from 'react';

function ScrollToTop() {
  const { pathname } = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [pathname]);
  return null;
}
import { Toaster } from 'sonner';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Box } from '@mui/material';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import UpdateProfileForm from "./components/forms/UpdateProfileForm";
import ShelterDetailPage from './pages/ShelterDetailPage';
import HomePage from './pages/HomePage';
import CreateNeedPage from './pages/CreateNeedPage';
import EditNeedPage from './pages/EditNeedPage';
import ShelterNeedsPage from './pages/ShelterNeedsPage';
import NeedDetailsPage from './pages/NeedDetailsPage';
import type { ReactNode } from 'react';
import EditShelterPage from './pages/EditShelterPage';
import CreatePledgePage from './pages/CreatePledgePage';
import MyPledgesPage from './pages/MyPledgesPage';
import ManagePledgesPage from './pages/ManagerPledgesPage';
import ContributorsPage from './pages/ContributorsPage';
import ScrollToTopButton from './components/ScrollToTopButton';
import AppLayout from './layouts/AppLayout';

function RequireAuth({ children }: { children: ReactNode }) {
  const { isLoggedIn } = useAuth();
  return isLoggedIn ? <>{children}</> : <Navigate to="/login" replace />;
}

function RequireManager({ children }: { children: ReactNode }) {
  const { isLoggedIn, isManager } = useAuth();
  if (!isLoggedIn) return <Navigate to="/login" replace />;
  if (!isManager) return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
}

function GuestOnly({ children }: { children: ReactNode }) {
  const { isLoggedIn } = useAuth();
  return isLoggedIn ? <Navigate to="/dashboard" replace /> : <>{children}</>;
}

function RequireCitizen({ children }: { children: ReactNode }) {
  const { isLoggedIn, user } = useAuth();
  if (!isLoggedIn) return <Navigate to="/login" replace />;
  if (user?.role !== 'CITIZEN') return <Navigate to="/dashboard" replace />;
  return <>{children}</>;
}

function AppRoutes() {
  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100dvh', bgcolor: '#f0f2f5' }}>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<GuestOnly><LoginPage /></GuestOnly>} />
          <Route path="/register" element={<GuestOnly><RegisterPage /></GuestOnly>} />
          <Route path="/dashboard" element={<RequireAuth><DashboardPage /></RequireAuth>} />

          {/* More specific path first so "needs/new" is not captured as :id */}
          <Route
            path="/shelters/:id/needs/new"
            element={(
              <RequireManager>
                <CreateNeedPage />
              </RequireManager>
            )}
          />
          <Route
            path="/shelters/:id/needs/:needId/edit"
            element={(
              <RequireManager>
                <EditNeedPage />
              </RequireManager>
            )}
          />
          <Route
            path="/shelters/:id/needs/:needId"
            element={<RequireAuth><NeedDetailsPage /></RequireAuth>}
          />
          <Route
            path="/shelters/:id/needs"
            element={<RequireAuth><ShelterNeedsPage /></RequireAuth>}
          />
          <Route path="/profile" element={<RequireAuth><UpdateProfileForm /></RequireAuth>} />
          <Route path="/shelters/:id" element={<RequireManager><ShelterDetailPage /></RequireManager>} />
          <Route path="/shelters/:id/edit" element={<RequireManager><EditShelterPage /></RequireManager>} />
          <Route path="/shelters/:shelterId/needs/:needId/pledges" element={<RequireCitizen><CreatePledgePage /></RequireCitizen>} />
          <Route path="/shelters/:shelterId/pledges" element={<RequireCitizen><MyPledgesPage /></RequireCitizen>} />
          <Route path="/manager/shelters/:shelterId/pledges" element={<RequireManager><ManagePledgesPage /></RequireManager>} />
          <Route path="/manager/contributors" element={<RequireManager><ContributorsPage /></RequireManager>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Box>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <ScrollToTop />
        <AppRoutes />
        <ScrollToTopButton />
        <Toaster position="bottom-center" richColors closeButton />
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
