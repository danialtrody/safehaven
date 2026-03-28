import { useState } from 'react';

export interface Coords {
  lat: number;
  lng: number;
}

export interface GeolocationState {
  coords: Coords | null;
  loading: boolean;
  error: string | null;
  request: () => void;
}

export function useGeolocation(): GeolocationState {
  const [coords, setCoords] = useState<Coords | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  function request() {
    if (!navigator.geolocation) {
      setError('Geolocation is not supported by your browser');
      return;
    }
    setLoading(true);
    setError(null);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setCoords({ lat: pos.coords.latitude, lng: pos.coords.longitude });
        setLoading(false);
      },
      (err) => {
        setError(
          err.code === 1
            ? 'Location access denied. Please allow location access and try again.'
            : 'Unable to retrieve your location.'
        );
        setLoading(false);
      }
    );
  }

  return { coords, loading, error, request };
}
