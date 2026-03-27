import { useEffect, useState } from "react";
import type { ShelterResponse } from "../types";
import { shelterApi } from "../api/shelter";

export function useShelter(id: string | undefined) {
  const [shelter, setShelter] = useState<ShelterResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function loadShelter() {
      if (!id) return
      try {
        const data = await shelterApi.getById(id);
        setShelter(data);
      } catch (error) {
        setError(error as Error);
      } finally {
        setLoading(false);
      }
    }

    if (id) {
      loadShelter();
    } else {
      setError(new Error("No shelter ID provided"));
      setLoading(false);
    }
  }, [id]);

  return { shelter, loading, error };
}
