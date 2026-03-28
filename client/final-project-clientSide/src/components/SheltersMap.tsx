import { useEffect, useMemo, useState } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import {
  Box,
  Button,
  Typography,
  Slider,
  Alert,
  CircularProgress,
  Chip,
} from '@mui/material';
import MyLocationIcon from '@mui/icons-material/MyLocation';
import type { ShelterResponse } from '../types';
import { useGeolocation } from '../hooks/useGeolocation';
import { getDistanceKm } from '../utils/distance';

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

const STATUS_COLORS: Record<string, string> = {
  OPEN: '#2e7d32',
  CLOSED: '#c62828',
  FULL: '#e65100',
};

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
  const [n, setN] = useState(5);

  const sheltersWithCoords = useMemo(
    () => shelters.filter((s) => s.latitude != null && s.longitude != null),
    [shelters]
  );

  const displayed = useMemo(() => {
    if (!coords) return sheltersWithCoords;
    return [...sheltersWithCoords]
      .map((s) => ({
        ...s,
        _dist: getDistanceKm(coords.lat, coords.lng, s.latitude, s.longitude),
      }))
      .sort((a, b) => a._dist - b._dist)
      .slice(0, n);
  }, [coords, sheltersWithCoords, n]);

  // Default center: Israel
  const defaultCenter: [number, number] = [31.5, 34.8];
  const mapCenter: [number, number] = coords
    ? [coords.lat, coords.lng]
    : defaultCenter;

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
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
              Show closest:
            </Typography>
            <Slider
              value={n}
              onChange={(_, val) => setN(val as number)}
              min={1}
              max={Math.min(20, sheltersWithCoords.length)}
              step={1}
              valueLabelDisplay="auto"
              size="small"
              sx={{ flex: 1 }}
            />
            <Typography variant="body2" fontWeight={700} sx={{ minWidth: 24 }}>
              {n}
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
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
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
              <Popup>
                <Box sx={{ minWidth: 160 }}>
                  <Typography fontWeight={700} fontSize={14} gutterBottom>
                    {shelter.name}
                  </Typography>
                  <Typography fontSize={12} color="text.secondary">
                    {shelter.address?.city}
                    {shelter.address?.street ? `, ${shelter.address.street}` : ''}
                  </Typography>
                  <Box
                    sx={{
                      mt: 0.5,
                      display: 'inline-block',
                      px: 1,
                      py: 0.25,
                      borderRadius: 1,
                      bgcolor: STATUS_COLORS[shelter.status] ?? '#757575',
                      color: 'white',
                      fontSize: 11,
                      fontWeight: 700,
                    }}
                  >
                    {shelter.status}
                  </Box>
                  {'_dist' in shelter && (
                    <Typography fontSize={12} mt={0.5}>
                      📏 {(shelter as ShelterResponse & { _dist: number })._dist.toFixed(1)} km away
                    </Typography>
                  )}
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
    </Box>
  );
}
