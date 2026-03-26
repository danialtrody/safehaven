import type { NeedResponse } from '../types';
import api from './axiosInstance';

interface NeedsListResponse {
  needs: NeedResponse[];
}

export const needsApi = {
  async getAll(shelterId: string): Promise<NeedResponse[]> {
    const res = await api.get<NeedsListResponse>(`/shelters/${shelterId}/needs`);
    return res.data.needs;
  },
};
