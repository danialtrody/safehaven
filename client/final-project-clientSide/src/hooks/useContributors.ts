import { useEffect, useState } from 'react';
import type { Contributor } from '../types';
import { pledgeApi } from '../api/pledges';
import { userApi } from '../api/user';

export function useContributors() {
  const [contributors, setContributors] = useState<Contributor[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    let cancelled = false;
    pledgeApi
      .getContributors()
      .then((data) => { if (!cancelled) setContributors(data); })
      .catch((err) => { if (!cancelled) setError(err as Error); })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, []);

  async function toggleBlock(userId: string, currentlyBlocked: boolean) {
    const nextValue = !currentlyBlocked;

    setContributors((prev) =>
      prev.map((c) => {
        if (c.id !== userId) return c;
        const pledge_counts =
          nextValue
            ? {
                ...c.pledge_counts,
                cancelled: c.pledge_counts.cancelled + c.pledge_counts.active + c.pledge_counts.pending,
                active: 0,
                pending: 0,
              }
            : c.pledge_counts;
        return { ...c, is_blocked: nextValue, pledge_counts };
      })
    );

    try {
      return await userApi.blockUser(userId, { is_blocked: nextValue });
    } catch (err) {
      setContributors((prev) =>
        prev.map((c) => (c.id === userId ? { ...c, is_blocked: currentlyBlocked } : c))
      );
      throw err;
    }
  }

  return { contributors, loading, error, toggleBlock };
}
