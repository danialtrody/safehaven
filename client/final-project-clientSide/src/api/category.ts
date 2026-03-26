import type { CategoriesListResponse, CategoryResponse, CreateCategoryRequest } from '../types';
import api from './axiosInstance';

export const categoryApi = {
  /**
   * GET /categories — requires auth (JWT cookie). Page size is decided by the server.
   */
  async list(): Promise<CategoriesListResponse> {
    const res = await api.get<CategoriesListResponse>('/categories');
    return res.data;
  },

  /**
   * POST /categories — MANAGER only; returns the created category (id + name).
   */
  async create(data: CreateCategoryRequest): Promise<CategoryResponse> {
    const res = await api.post<CategoryResponse>('/categories', data);
    return res.data;
  },
};
