import { useEffect, useState } from 'react';
import type { ShelterResponse } from '../types';
import { shelterApi } from '../api/shelter';

export function useShelter(id: string | undefined) {
  const [shelter, setShelter] = useState<ShelterResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    shelterApi
      .getById(id)
      .then(setShelter)
      .catch((err) => setError(err as Error))
      .finally(() => setLoading(false));
  }, [id]);

  return { shelter, loading, error };
}
