
import type { CreateShelterRequest, ShelterResponse, SheltersListResponse } from '../types';
import api from './axiosInstance';


export const shelterApi = {
  async getAll(page = 1, limit = 12): Promise<SheltersListResponse> {
    const res = await api.get<SheltersListResponse>('/shelters', { params: { page, limit } });
    return res.data;
  },

  async getById(id: string): Promise<ShelterResponse> {
    const res = await api.get<ShelterResponse>(`/shelters/${id}`);
    return res.data;
  },

  async create(data: CreateShelterRequest): Promise<ShelterResponse> {
    const res = await api.post<ShelterResponse>('/shelters', data);
    return res.data;
  },

  async update(id: string, data: Partial<CreateShelterRequest>): Promise<ShelterResponse> {
    const res = await api.patch<ShelterResponse>(`/shelters/${id}`, data);
    return res.data;
  },

  async getPledgedShelters(): Promise<SheltersListResponse> {
    const res = await api.get<SheltersListResponse>('/shelters/self/pledged-shelters');
    return res.data;
  },

};