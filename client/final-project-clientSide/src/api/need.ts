import type { CreateNeedRequest, NeedResponse, NeedsListResponse } from '../types';
import api from './axiosInstance';

export const needApi = {
  /**
   * GET /shelters/{shelter_id}/needs — used to load `categories` for the create form.
   */
  async listShelterNeeds(
    shelterId: string,
    params?: { page?: number; limit?: number },
  ): Promise<NeedsListResponse> {
    const res = await api.get<NeedsListResponse>(`/shelters/${shelterId}/needs`, {
      params: { page: params?.page ?? 1, limit: params?.limit ?? 20 },
    });
    return res.data;
  },

  /**
   * POST /shelters/{shelter_id}/needs — MANAGER only; user from JWT/cookie.
   */
  async createNeed(shelterId: string, data: CreateNeedRequest): Promise<NeedResponse> {
    const res = await api.post<NeedResponse>(`/shelters/${shelterId}/needs`, data);
    return res.data;
  },
};
