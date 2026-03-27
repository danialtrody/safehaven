import { useEffect, useState } from "react";
import type { ShelterResponse } from "../types";
import { shelterApi } from "../api/shelter";

export function useShelters() {
  const [shelters, setShelters] = useState<ShelterResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    loadShelters();
  }, []);

  async function loadShelters() {
    try {
      const data = await shelterApi.getAll();
      setShelters(data.shelters ?? []);
    } catch (error) {
      setError(error as Error);
    } finally {
      setLoading(false);
    }
  }
  return { shelters, loading, error, refetch: loadShelters };
}

export function usePledgedShelters() {
  const [shelters, setShelters] = useState<ShelterResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    loadPledgedShelters();
  }, []);

  async function loadPledgedShelters() {
    try {
      const data = await shelterApi.getPledgedShelters();
      setShelters(data ?? []);
    } catch (error) {
      setError(error as Error);
    } finally {
      setLoading(false);
    }
  }

  return { shelters, loading, error, refetch: loadPledgedShelters };
}
