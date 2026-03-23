import type { CreateShelterRequest, ShelterResponse } from '../types';
import api from './axiosInstance';

export const shelterApi = {
  // async getAll(): Promise<ShelterResponse[]> {

  //   // --- REAL FETCH (remove the // below when backend is ready) ---
  //   // const res = await fetch(`${BASE_URL}/shelters`);
  //   // if (!res.ok) {
  //   //   throw new Error(`Failed to fetch shelters: ${res.status}`);
  //   // }
  //   // const data = await res.json() as SheltersListResponse;
  //   // return data.shelters;

  //    // --- MOCK ---
  //   await delay();
  //   return getShelters();
  // },

  // async getById(id: string): Promise<ShelterResponse> {

  //   // --- REAL FETCH (remove the // below when backend is ready) ---
  //   // const res = await fetch(`${BASE_URL}/shelters/${id}`);
  //   // if (!res.ok) {
  //   //   throw new Error(`Shelter not found: ${res.status}`);
  //   // }
  //   // return res.json() as Promise<ShelterResponse>;

  //   // --- MOCK ---
  //   await delay();
  //   const shelters = getShelters();
  //   const shelter = shelters.find((s) => s.id === id);

  //   if (!shelter) {
  //     throw new Error('Shelter not found');
  //   }

  //   return shelter;
  // },  

  async create(data: CreateShelterRequest): Promise<ShelterResponse> {

    const res = await api.post<ShelterResponse>('/shelters', data);
    return res.data;
  },

};