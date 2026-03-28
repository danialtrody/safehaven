import { useEffect, useState } from 'react';
import { MapContainer, TileLayer, Marker, useMapEvents } from 'react-leaflet';
import L from 'leaflet';
import {
  Box,
  Button,
  Typography,
  Alert,
  CircularProgress,
  Collapse,
  Chip,
} from '@mui/material';
import MyLocationIcon from '@mui/icons-material/MyLocation';
import MapIcon from '@mui/icons-material/Map';
import { useGeolocation } from '../hooks/useGeolocation';

// Fix Leaflet default icons
delete (L.Icon.Default.prototype as unknown as Record<string, unknown>)._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
});

interface LatLng {
  lat: number;
  lng: number;
}

interface Props {
  value: LatLng | null;
  onChange: (coords: LatLng) => void;
  error?: string;
}

/** Handles map click events to place marker */
function ClickHandler({ onMapClick }: { onMapClick: (latlng: LatLng) => void }) {
  useMapEvents({
    click(e) {
      onMapClick({ lat: e.latlng.lat, lng: e.latlng.lng });
    },
  });
  return null;
}

/** Moves map view to new center when coords change */
function RecenterMap({ coords }: { coords: LatLng }) {
  const map = useMapEvents({});
  useEffect(() => {
    map.setView([coords.lat, coords.lng], 15);
  }, [coords.lat, coords.lng, map]);
  return null;
}

export default function LocationPickerMap({ value, onChange, error }: Props) {
  const [mapOpen, setMapOpen] = useState(false);
  const { coords: geoCoords, loading: geoLoading, error: geoError, request: requestGeo } = useGeolocation();

  // When geolocation resolves, update parent
  useEffect(() => {
    if (geoCoords) {
      onChange(geoCoords);
      setMapOpen(true);
    }
  }, [geoCoords]);

  const handleUseMyLocation = () => {
    requestGeo();
    setMapOpen(true);
  };

  const center: [number, number] = value
    ? [value.lat, value.lng]
    : [31.5, 34.8]; // Israel default

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
      <Typography variant="body2" fontWeight={600} color="text.secondary">
        Shelter Location *
      </Typography>

      {/* Action buttons */}
      <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
        <Button
          variant="outlined"
          size="small"
          startIcon={geoLoading ? <CircularProgress size={14} /> : <MyLocationIcon />}
          onClick={handleUseMyLocation}
          disabled={geoLoading}
        >
          Use My Location
        </Button>
        <Button
          variant="outlined"
          size="small"
          startIcon={<MapIcon />}
          onClick={() => setMapOpen((p) => !p)}
        >
          {mapOpen ? 'Hide Map' : 'Pick on Map'}
        </Button>
      </Box>

      {/* Selected coords display */}
      {value && (
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Chip
            label={`Lat: ${value.lat.toFixed(5)}`}
            size="small"
            color="primary"
            variant="outlined"
          />
          <Chip
            label={`Lng: ${value.lng.toFixed(5)}`}
            size="small"
            color="primary"
            variant="outlined"
          />
        </Box>
      )}

      {/* Errors */}
      {geoError && <Alert severity="warning" sx={{ py: 0.5 }}>{geoError}</Alert>}
      {error && !value && <Alert severity="error" sx={{ py: 0.5 }}>{error}</Alert>}

      {/* Map picker */}
      <Collapse in={mapOpen}>
        <Box
          sx={{
            height: 280,
            borderRadius: 2,
            overflow: 'hidden',
            border: '1px solid',
            borderColor: error && !value ? 'error.main' : 'grey.300',
            mt: 0.5,
          }}
        >
          <MapContainer
            center={center}
            zoom={value ? 15 : 8}
            style={{ height: '100%', width: '100%' }}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <ClickHandler onMapClick={onChange} />
            {value && (
              <>
                <RecenterMap coords={value} />
                <Marker position={[value.lat, value.lng]} />
              </>
            )}
          </MapContainer>
        </Box>
        <Typography variant="caption" color="text.secondary">
          Click anywhere on the map to place the shelter marker
        </Typography>
      </Collapse>
    </Box>
  );
}
