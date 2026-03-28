import { useCallback, useEffect, useState } from 'react';
import type { NeedCategory, NeedResponse } from '../types';
import { needApi } from '../api/need';
import type { ListShelterNeedsParams } from '../api/need';

export function useNeeds(shelterId: string | undefined, params?: ListShelterNeedsParams) {
  const [needs, setNeeds] = useState<NeedResponse[]>([]);
  const [categories, setCategories] = useState<NeedCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  const [refetchNonce, setRefetchNonce] = useState(0);
  const [total, setTotal] = useState(0);
  /** Page size comes from the API response (`NeedsListResponse.limit`), not from the client. */
  const [pageSize, setPageSize] = useState(20);

  useEffect(() => {
    if (!shelterId) {
      setLoading(false);
      return;
    }
    let cancelled = false;
    (async () => {
      setLoading(true);
      setError(null);
      try {
        const res = await needApi.listShelterNeeds(shelterId, params);
        if (!cancelled) {
          setNeeds(res.needs ?? []);
          setCategories(res.categories ?? []);
          setTotal(res.total ?? 0);
          const lim = res.limit;
          if (typeof lim === 'number' && lim > 0) {
            setPageSize(lim);
          }
        }
      } catch (e) {
        if (!cancelled) {
          setNeeds([]);
          setCategories([]);
          setTotal(0);
          setError(
            e instanceof Error
              ? new Error(e.message.trim() || 'Could not load needs')
              : new Error('Could not load needs'),
          );
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [shelterId, params?.page, params?.priority, params?.category_id, refetchNonce]);

  const refetch = useCallback(() => {
    setRefetchNonce((n) => n + 1);
  }, []);

  return {
    needs,
    categories,
    loading,
    error,
    clearError: () => setError(null),
    total,
    pageSize,
    refetch,
  };
}
