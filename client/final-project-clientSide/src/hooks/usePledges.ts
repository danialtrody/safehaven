import { useEffect, useState } from 'react';
import type { NeedResponse, PledgeResponse, ShelterResponse } from '../types';
import { pledgeApi } from '../api/pledges';
import { shelterApi } from '../api/shelter';
import { needsApi } from '../api/needs';

export function useMyPledges(shelterId: string | undefined) {
  const [pledges, setPledges] = useState<PledgeResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await pledgeApi.getSelf(shelterId!);
        setPledges(data);
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    }

    if (shelterId) {
      load();
    } else {
      setLoading(false);
    }
  }, [shelterId]);

  return { pledges, loading, error };
}

export interface ShelterWithPledges {
  shelter: ShelterResponse;
  pledges: PledgeResponse[];
  needs: NeedResponse[];
}

export function useAllMyPledges() {
  const [data, setData] = useState<ShelterWithPledges[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const sheltersRes = await shelterApi.getAll();
        const shelters = sheltersRes.shelters ?? [];
        const results = await Promise.all(
          shelters.map(async (shelter) => {
            try {
              const [pledges, needs] = await Promise.all([
                pledgeApi.getSelf(shelter.id),
                needsApi.getAll(shelter.id),
              ]);
              return { shelter, pledges, needs };
            } catch {
              return { shelter, pledges: [], needs: [] };
            }
          })
        );
        setData(results.filter((r) => r.pledges.length > 0));
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  return { data, loading, error };
}

export function useShelterPledges(shelterId: string | undefined, params?: import('../types').PledgesParams) {
  const [pledges, setPledges] = useState<PledgeResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const data = await pledgeApi.getAllForManager(shelterId!, params);
        setPledges(data);
      } catch (err) {
        setError(err as Error);
      } finally {
        setLoading(false);
      }
    }

    if (shelterId) {
      load();
    } else {
      setLoading(false);
    }
  }, [shelterId, params?.status]);

  return { pledges, loading, error };
}
