import type {
  CreateNeedRequest,
  NeedPriority,
  NeedResponse,
  NeedsListResponse,
  UpdateNeedRequest,
} from '../types';
import api from './axiosInstance';

export type ListShelterNeedsParams = {
  page?: number;
  /** Server allows 1–100; omit for server default (20). */
  limit?: number;
  priority?: NeedPriority;
  category_id?: string;
};

export const needApi = {
  /**
   * GET /shelters/{shelter_id}/needs — paginated needs plus `categories` for display/filtering.
   */
  async listShelterNeeds(
    shelterId: string,
    params?: ListShelterNeedsParams,
  ): Promise<NeedsListResponse> {
    const res = await api.get<NeedsListResponse>(`/shelters/${shelterId}/needs`, {
      params: {
        page: params?.page ?? 1,
        ...(typeof params?.limit === 'number' ? { limit: params.limit } : {}),
        ...(params?.priority ? { priority: params.priority } : {}),
        ...(params?.category_id ? { category_id: params.category_id } : {}),
      },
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

  /**
   * PATCH /shelters/{shelter_id}/needs/{need_id} — MANAGER only; body is partial.
   */
  async updateNeed(shelterId: string, needId: string, data: UpdateNeedRequest): Promise<NeedResponse> {
    const res = await api.patch<NeedResponse>(`/shelters/${shelterId}/needs/${needId}`, data);
    return res.data;
  },

  /**
   * DELETE /shelters/{shelter_id}/needs/{need_id} — MANAGER only; 204 No Content on success.
   */
  async deleteNeed(shelterId: string, needId: string): Promise<void> {
    await api.delete(`/shelters/${shelterId}/needs/${needId}`);
  },

  /**
   * Resolves one need by id using GET /shelters/{shelter_id}/needs (paginated).
   * The backend does not expose GET .../needs/{need_id}; we walk pages until found.
   */
  async getNeedById(shelterId: string, needId: string): Promise<NeedResponse> {
    const pageLimit = 100;
    let page = 1;
    while (true) {
      const res = await this.listShelterNeeds(shelterId, { page, limit: pageLimit });
      const found = res.needs.find((n) => n.id === needId);
      if (found) return found;

      const effectiveLimit = res.limit > 0 ? res.limit : pageLimit;
      const total = res.total ?? 0;
      const seen = page * effectiveLimit;
      if (seen >= total || res.needs.length === 0) {
        throw new Error('Not Found');
      }
      page += 1;
    }
  },
};
