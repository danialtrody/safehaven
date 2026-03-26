import { useEffect, useState } from 'react';
import type { NeedResponse } from '../types';
import { needsApi } from '../api/needs';

export function useNeeds(shelterId: string | undefined) {
  const [needs, setNeeds] = useState<NeedResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function loadNeeds() {
      try {
        const data = await needsApi.getAll(shelterId!);
        setNeeds(data);
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    }

    if (shelterId) {
      loadNeeds();
    } else {
      setLoading(false);
    }
  }, [shelterId]);

  return { needs, loading, error };
}
