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

const INFINITE_LIMIT = 12;

export function useSheltersInfinite() {
  const [shelters, setShelters] = useState<ShelterResponse[]>([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    shelterApi
      .getAll(page, INFINITE_LIMIT)
      .then((data) => {
        if (cancelled) return;
        setShelters((prev) => (page === 1 ? data.shelters : [...prev, ...data.shelters]));
        setHasMore(page * INFINITE_LIMIT < data.total);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err as Error);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => { cancelled = true; };
  }, [page]);

  const loadMore = () => {
    if (!loading && hasMore) setPage((p) => p + 1);
  };

  return { shelters, loading, error, hasMore, loadMore };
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
      setShelters(data.shelters ?? []);
    } catch (error) {
      setError(error as Error);
    } finally {
      setLoading(false);
    }
  }

  return { shelters, loading, error, refetch: loadPledgedShelters };
}
