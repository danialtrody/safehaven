import { useEffect, useState } from 'react';
import type { NeedResponse, PledgeResponse, PledgeStatus, ShelterResponse } from '../types';
import { pledgeApi } from '../api/pledges';

export function useMyPledges(shelterId: string | undefined) {
  const [pledges, setPledges] = useState<PledgeResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function loadShelterPledges() {
      try {
        const data = await pledgeApi.getSelf(shelterId!);
        setPledges(data.pledges);
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    }

    if (shelterId) {
      loadShelterPledges();
    } else {
      setLoading(false);
    }
  }, [shelterId]);

  const updatePledge = (pledgeId: string, newStatus: PledgeStatus) => {
    setPledges((prev) => prev.map((p) => (p.id === pledgeId ? { ...p, status: newStatus } : p)));
  };

  return { pledges, loading, error, updatePledge };
}

export interface ShelterWithPledges {
  shelter: ShelterResponse;
  pledges: PledgeResponse[];
  needs: NeedResponse[];
}


const INFINITE_LIMIT = 5;

export function useShelterPledgesInfinite(shelterId: string | undefined, status?: PledgeStatus, categoryId?: string) {
  const [pledges, setPledges] = useState<PledgeResponse[]>([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    setPledges([]);
    setPage(1);
    setHasMore(true);
    setError(null);
  }, [shelterId, status, categoryId]);

  useEffect(() => {
    if (!shelterId) return;

    let cancelled = false;
    setLoading(true);

    pledgeApi
      .getAllForManager(shelterId, { page, limit: INFINITE_LIMIT, status, ...(categoryId ? { category_id: categoryId } : {}) })
      .then((data) => {
        if (cancelled) return;
        setPledges((prev) => (page === 1 ? data.pledges : [...prev, ...data.pledges]));
        setHasMore(page * INFINITE_LIMIT < data.total);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err as Error);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [shelterId, page, status, categoryId]);

  const loadMore = () => {
    if (!loading && hasMore) setPage((p) => p + 1);
  };

  const updatePledge = (pledgeId: string, newStatus: PledgeStatus) => {
    setPledges((prev) => prev.map((p) => (p.id === pledgeId ? { ...p, status: newStatus } : p)));
  };

  return { pledges, loading, error, hasMore, loadMore, updatePledge };
}

export function useMyPledgesInfinite(shelterId: string | undefined, status?: PledgeStatus, categoryId?: string) {
  const [pledges, setPledges] = useState<PledgeResponse[]>([]);
  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    setPledges([]);
    setPage(1);
    setHasMore(true);
    setError(null);
  }, [shelterId, status, categoryId]);

  useEffect(() => {
    if (!shelterId) return;

    let cancelled = false;
    setLoading(true);

    pledgeApi
      .getSelf(shelterId, { page, limit: INFINITE_LIMIT, status, ...(categoryId ? { category_id: categoryId } : {}) })
      .then((data) => {
        if (cancelled) return;
        setPledges((prev) => (page === 1 ? data.pledges : [...prev, ...data.pledges]));
        setHasMore(page * INFINITE_LIMIT < data.total);
      })
      .catch((err) => {
        if (cancelled) return;
        setError(err as Error);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [shelterId, page, status, categoryId]);

  const loadMore = () => {
    if (!loading && hasMore) setPage((p) => p + 1);
  };

  const updatePledge = (pledgeId: string, newStatus: PledgeStatus) => {
    setPledges((prev) => prev.map((p) => (p.id === pledgeId ? { ...p, status: newStatus } : p)));
  };

  return { pledges, loading, error, hasMore, loadMore, updatePledge };
}
