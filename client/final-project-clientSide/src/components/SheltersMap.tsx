import { useEffect, useMemo, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import { useNavigate } from 'react-router-dom';
import L from 'leaflet';
import {
  Box,
  Button,
  Typography,
  Slider,
  Alert,
  CircularProgress,
  Chip,
  GlobalStyles,
} from '@mui/material';
import MyLocationIcon from '@mui/icons-material/MyLocation';
import type { ShelterResponse } from '../types';
import { useGeolocation } from '../hooks/useGeolocation';
import { getDistanceKm } from '../utils/distance';
import { useAuth } from '../context/AuthContext';
import ShelterModal from './ShelterModal';
import HomeIcon from '@mui/icons-material/Home';
import LocationOnIcon from '@mui/icons-material/LocationOn';
import PeopleIcon from '@mui/icons-material/People';
import AccessibleIcon from '@mui/icons-material/Accessible';
import PetsIcon from '@mui/icons-material/Pets';
import BlockIcon from '@mui/icons-material/Block';
import DirectionsIcon from '@mui/icons-material/Directions';

// Fix default marker icons broken by Webpack/Vite
delete (L.Icon.Default.prototype as unknown as Record<string, unknown>)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

const userIcon = new L.Icon({
  iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

/** Fly to user location when coords change */
function FlyToUser({ lat, lng }: { lat: number; lng: number }) {
  const map = useMap();
  useEffect(() => {
    map.flyTo([lat, lng], 13, { duration: 1.2 });
  }, [lat, lng, map]);
  return null;
}

interface Props {
  shelters: ShelterResponse[];
}

export default function SheltersMap({ shelters }: Props) {
  const { coords, loading, error, request } = useGeolocation();
  const [radius, setRadius] = useState(10);
  const [selectedShelter, setSelectedShelter] = useState<ShelterResponse | null>(null);
  const navigate = useNavigate();
  const { user } = useAuth();
  const isCitizen = user?.role === 'CITIZEN';

  const sheltersWithCoords = useMemo(
    () => shelters.filter((s) => s.latitude != null && s.longitude != null),
    [shelters]
  );

  const displayed = useMemo(() => {
    if (!coords) return sheltersWithCoords;
    return sheltersWithCoords
      .map((s) => ({
        ...s,
        _dist: getDistanceKm(coords.lat, coords.lng, s.latitude, s.longitude),
      }))
      .filter((s) => s._dist <= radius);
  }, [coords, sheltersWithCoords, radius]);

  // Default center: Israel
  const defaultCenter: [number, number] = [31.5, 34.8];
  const mapCenter: [number, number] = coords
    ? [coords.lat, coords.lng]
    : defaultCenter;

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
      <GlobalStyles styles={{
        '.shelter-popup .leaflet-popup-content-wrapper': {
          background: 'transparent !important',
          boxShadow: 'none !important',
          padding: '0 !important',
          borderRadius: '0 !important',
        },
        '.shelter-popup .leaflet-popup-content': {
          margin: '0 !important',
        },
        '.shelter-popup .leaflet-popup-tip-container': {
          display: 'none !important',
        },
        '.shelter-popup .leaflet-popup-close-button': {
          display: 'none !important',
        },
      }} />
      {/* Controls panel */}
      <Box
        sx={{
          display: 'flex',
          flexWrap: 'wrap',
          alignItems: 'center',
          gap: 2,
          p: 2,
          bgcolor: 'grey.50',
          borderRadius: 2,
          border: '1px solid',
          borderColor: 'grey.200',
        }}
      >
        <Button
          variant="contained"
          startIcon={loading ? <CircularProgress size={16} color="inherit" /> : <MyLocationIcon />}
          onClick={request}
          disabled={loading}
          size="small"
        >
          {coords ? 'Update My Location' : 'Find Closest Shelters'}
        </Button>

        {coords && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flex: 1, minWidth: 220 }}>
            <Typography variant="body2" fontWeight={600} noWrap>
              Radius:
            </Typography>
            <Slider
              value={radius}
              onChange={(_, val) => setRadius(val as number)}
              min={1}
              max={100}
              step={1}
              valueLabelDisplay="auto"
              valueLabelFormat={(v) => `${v} km`}
              size="small"
              sx={{ flex: 1 }}
            />
            <Typography variant="body2" fontWeight={700} sx={{ minWidth: 40 }}>
              {radius} km
            </Typography>
          </Box>
        )}

        {coords && (
          <Chip
            label={`Showing ${displayed.length} shelter${displayed.length !== 1 ? 's' : ''}`}
            color="primary"
            size="small"
          />
        )}
      </Box>

      {error && (
        <Alert severity="warning">{error}</Alert>
      )}

      {/* Map */}
      <Box sx={{ height: 520, borderRadius: 2, overflow: 'hidden', border: '1px solid', borderColor: 'grey.200' }}>
        <MapContainer
          center={mapCenter}
          zoom={coords ? 13 : 8}
          style={{ height: '100%', width: '100%' }}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
            url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
          />

          {coords && <FlyToUser lat={coords.lat} lng={coords.lng} />}

          {/* User location marker */}
          {coords && (
            <Marker position={[coords.lat, coords.lng]} icon={userIcon}>
              <Popup>
                <Typography fontWeight={700}>📍 Your Location</Typography>
              </Popup>
            </Marker>
          )}

          {/* Shelter markers */}
          {displayed.map((shelter) => (
            <Marker
              key={shelter.id}
              position={[shelter.latitude, shelter.longitude]}
            >
              <Popup minWidth={220} maxWidth={240} className="shelter-popup" closeButton={false}>
                <Box sx={{ width: 210, display: 'flex', flexDirection: 'column', gap: 0.75, bgcolor: 'white', borderRadius: 2, overflow: 'hidden', boxShadow: 3 }}>
                  {/* Icon header */}
                  <Box sx={{ display: 'flex', justifyContent: 'center', py: 1, bgcolor: shelter.status === 'OPEN' ? '#e8f5e9' : '#fdecea' }}>
                    <HomeIcon sx={{ fontSize: 28, color: shelter.status === 'OPEN' ? 'success.main' : 'error.light' }} />
                  </Box>

                  <Box sx={{ px: 1.5, pb: 1.5, display: 'flex', flexDirection: 'column', gap: 0.75 }}>
                  {/* Name + status */}

                  <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 0.5 }}>
                    <Typography fontWeight={700} sx={{ fontSize: '0.875rem', lineHeight: 1.2 }}>
                      {shelter.name}
                    </Typography>
                    <Chip
                      label={shelter.status}
                      size="small"
                      color={shelter.status === 'OPEN' ? 'success' : 'error'}
                      sx={{ flexShrink: 0, fontWeight: 600, fontSize: '0.7rem', height: 20 }}
                    />
                  </Box>

                  {/* City */}
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                    <LocationOnIcon sx={{ fontSize: 13, color: 'text.secondary' }} />
                    <Typography variant="caption" color="text.secondary">
                      {shelter.address?.city ?? 'Unknown location'}
                    </Typography>
                  </Box>

                  {/* Feature chips */}
                  <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
                    {shelter.is_wheelchair_accessible && (
                      <Chip icon={<AccessibleIcon />} label="Accessible" size="small" variant="outlined" color="primary" sx={{ fontSize: '0.65rem', height: 20 }} />
                    )}
                    {shelter.pet_friendly && (
                      <Chip icon={<PetsIcon />} label="Pet Friendly" size="small" variant="outlined" color="primary" sx={{ fontSize: '0.65rem', height: 20 }} />
                    )}
                    {shelter.is_blocked && (
                      <Chip icon={<BlockIcon />} label="You are blocked" size="small" color="error" sx={{ fontSize: '0.65rem', height: 20 }} />
                    )}
                  </Box>

                  {/* Capacity */}
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                    <PeopleIcon sx={{ fontSize: 14, color: 'text.secondary' }} />
                    <Typography variant="caption" color="text.secondary">Capacity:</Typography>
                    <Typography variant="caption" fontWeight={700}>{shelter.max_capacity}</Typography>
                  </Box>

                  {/* Buttons */}
                  <Button variant="outlined" color="primary" size="small" fullWidth sx={{ fontSize: '0.75rem', py: 0.5 }} onClick={() => setSelectedShelter(shelter)}>
                    View Details
                  </Button>

                  {isCitizen && (
                    <Button variant="outlined" color="primary" size="small" fullWidth sx={{ fontSize: '0.75rem', py: 0.5 }} onClick={() => navigate(`/shelters/${shelter.id}/needs`)}>
                      View Needs
                    </Button>
                  )}
                  {isCitizen && (
                    <Button variant="outlined" color="primary" size="small" fullWidth sx={{ fontSize: '0.75rem', py: 0.5 }} onClick={() => navigate(`/shelters/${shelter.id}/pledges`)}>
                      My Pledges
                    </Button>
                  )}
                  <Button
                    variant="outlined"
                    size="small"
                    fullWidth
                    href={`https://waze.com/ul?ll=${shelter.latitude},${shelter.longitude}&navigate=yes`}
                    target="_blank"
                    rel="noopener noreferrer"
                    startIcon={<DirectionsIcon />}
                    sx={{ fontSize: '0.75rem', py: 0.5}}
                  >
                    Navigate with Waze
                  </Button>                  
                  </Box>
                </Box>
              </Popup>
            </Marker>
          ))}
        </MapContainer>
      </Box>

      {!coords && (
        <Typography variant="body2" color="text.secondary" textAlign="center">
          Click "Find Closest Shelters" to use your location and sort by distance.
          All shelters are shown on the map by default.
        </Typography>
      )}

      <ShelterModal
        shelter={selectedShelter}
        onClose={() => setSelectedShelter(null)}
      />
    </Box>
  );
}
