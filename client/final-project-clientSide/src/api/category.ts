import type { CategoriesListResponse } from '../types';
import api from './axiosInstance';

export const categoryApi = {
  /**
   * GET /categories — requires auth (JWT cookie).
   */
  async list(params?: { page?: number; limit?: number }): Promise<CategoriesListResponse> {
    const res = await api.get<CategoriesListResponse>('/categories', {
      params: {
        page: params?.page ?? 1,
        limit: params?.limit ?? 20,
      },
    });
    return res.data;
  },
};
