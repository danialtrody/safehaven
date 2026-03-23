
import type { CreateShelterRequest, ShelterResponse, SheltersListResponse } from '../types';
import api from './axiosInstance';


export const shelterApi = {
  async getAll(): Promise<SheltersListResponse> {
    const res = await api.get<SheltersListResponse>('/shelters');
    return res.data;
  },

  async getById(id: string): Promise<ShelterResponse> {
    const res = await api.get<ShelterResponse>(`/shelters/${id}`);
    return res.data;
  },

  // async update(id: string, data: Partial<CreateShelterRequest>): Promise<ShelterResponse> {
  // // --- REAL FETCH (remove when backend is ready) ---
  // // const res = await fetch(`${BASE_URL}/shelters/${id}`, {
  // //   method: 'PATCH',
  // //   headers: {
  // //     'Content-Type': 'application/json',
  // //     // Authorization: `Bearer ${token}`
  // //   },
  // //   body: JSON.stringify(data),
  // // });
  // //
  // // if (!res.ok) {
  // //   const err = await res.json().catch(() => ({}));
  // //   throw new Error(err?.message ?? `Update shelter failed: ${res.status}`);
  // // }
  // //
  // // return res.json() as Promise<ShelterResponse>;

  // // --- MOCK ---
  //   await delay();
  //   const shelters = getShelters();
  //   const index = shelters.findIndex((s) => s.id === id); 

  //   if (index === -1) {
  //     throw new Error('Shelter not found');
  //   }

  //   const updatedShelter = { ...shelters[index], ...data };
  //   shelters[index] = updatedShelter;
  //   saveShelters(shelters);
  //   return updatedShelter;
  // },

  async create(data: CreateShelterRequest): Promise<ShelterResponse> {


    const res = await api.post<ShelterResponse>('/shelters', data);
    return res.data;
  },

};