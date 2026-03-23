import type { CreateShelterRequest, ShelterResponse } from '../types';
import api from './axiosInstance';

export const shelterApi = {
  async create(data: CreateShelterRequest): Promise<ShelterResponse> {
    const res = await api.post<ShelterResponse>('/shelters', data);
    return res.data;
  },
};
