import {
  Box,
  Typography,
  Container,
  Alert,
  CircularProgress,
  ToggleButton,
  ToggleButtonGroup,
} from '@mui/material';

import ViewListIcon from '@mui/icons-material/ViewList';
import MapIcon from '@mui/icons-material/Map';
import { useState } from 'react';
import { useLocation } from 'react-router-dom';
import { useTheme } from '@mui/material/styles';
import useMediaQuery from '@mui/material/useMediaQuery';
import { useAuth } from '../context/AuthContext';
import { useSheltersInfinite } from '../hooks/useShelters';
import SheltersList from '../components/SheltersList';
import SheltersMap from '../components/SheltersMap';
import DesktopSignedInNavRow from '../layouts/DesktopSignedInNavRow';
import HomeHeroSection from '../components/home/HomeHeroSection';

type ViewMode = 'list' | 'map';

export default function HomePage() {
  const { user } = useAuth();
  const { pathname } = useLocation();
  const theme = useTheme();
  const isLgUp = useMediaQuery(theme.breakpoints.up('lg'));
  const { shelters, loading, error, hasMore, loadMore } = useSheltersInfinite();
  const [search, setSearch] = useState('');
  const [viewMode, setViewMode] = useState<ViewMode>('list');

  const filtered = shelters.filter((s) =>
    s.name.toLowerCase().includes(search.toLowerCase()) ||
    (s.address?.city ?? '').toLowerCase().includes(search.toLowerCase())
  );

  return (
    <Box>
      <HomeHeroSection search={search} onSearchChange={setSearch} />

      {user && isLgUp && user.role !== 'CITIZEN' && (
        <Box
          sx={{
            mt: 4,
            px: { xs: 2, sm: 3 },
          }}
        >
          <DesktopSignedInNavRow user={user} pathname={pathname} />
        </Box>
      )}

      <Container
        id="find-shelter"
        maxWidth={false}
        sx={{
          position: 'relative',
          zIndex: 1,
          mt:
            user
              ? 0
              : { xs: -2.5, sm: -3, md: -3.5 },
          pt: { xs: 3, sm: 3.5 },
          pb: 5,
          px: { xs: 2, sm: 3, md: 4 },
          borderRadius: { xs: '20px 20px 0 0', md: '24px 24px 0 0' },
          bgcolor: 'grey.50',
          boxShadow: '0 -12px 40px rgba(0,0,0,0.08)',
        }}
      >
        {loading && shelters.length === 0 && (
          <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
            <CircularProgress size={48} />
          </Box>
        )}

        {error && (
          <Box sx={{ maxWidth: 480, mx: 'auto' }}>
            <Alert severity="error" sx={{ mb: 2 }}>
              {error.message}
            </Alert>
          </Box>
        )}

        {!error && shelters.length > 0 && (
          <>
            <Box
              sx={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                flexWrap: 'wrap',
                gap: 1,
                mb: 2,
              }}
            >
              <Typography variant="h6" fontWeight={700}>
                {filtered.length === 0
                  ? 'No shelters found'
                  : `${filtered.length} shelter${filtered.length !== 1 ? 's' : ''} available`}
              </Typography>

              <ToggleButtonGroup
                value={viewMode}
                exclusive
                onChange={(_, val) => val && setViewMode(val)}
                size="small"
              >
                <ToggleButton value="list" aria-label="list view">
                  <ViewListIcon sx={{ mr: 0.5 }} fontSize="small" />
                  List
                </ToggleButton>
                <ToggleButton value="map" aria-label="map view">
                  <MapIcon sx={{ mr: 0.5 }} fontSize="small" />
                  Map
                </ToggleButton>
              </ToggleButtonGroup>
            </Box>

            {viewMode === 'list' ? (
              <SheltersList
                shelters={filtered}
                hasMore={hasMore}
                onLoadMore={loadMore}
                loading={loading}
              />
            ) : (
              <SheltersMap shelters={filtered} />
            )}
          </>
        )}
      </Container>
    </Box>
  );
}
