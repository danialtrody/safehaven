import type { CreateShelterRequest, ShelterResponse } from '../types';
// const BASE_URL = import.meta.env.VITE_API_BASE_URL;

// ── Fake in-browser database (remove when backend is ready) ──

function getShelters(): ShelterResponse[] {
  try {
    return JSON.parse(localStorage.getItem('fake_shelters') ?? '[]');
  } catch {
    return [];
  }
}


function saveShelters(shelters: ShelterResponse[]) {
  localStorage.setItem('fake_shelters', JSON.stringify(shelters));
}

function delay(ms = 500) {
  return new Promise((res) => setTimeout(res, ms));
}

export const shelterApi = {

  async getAll(): Promise<ShelterResponse[]> {

    // --- REAL FETCH (remove the // below when backend is ready) ---
    // const res = await fetch(`${BASE_URL}/shelters`);
    // if (!res.ok) {
    //   throw new Error(`Failed to fetch shelters: ${res.status}`);
    // }
    // return res.json() as Promise<ShelterResponse[]>;  
    
     // --- MOCK ---  
    await delay();
    return getShelters();
  },

  async getById(id: string): Promise<ShelterResponse> {

    // --- REAL FETCH (remove the // below when backend is ready) ---
    // const res = await fetch(`${BASE_URL}/shelters/${id}`);
    // if (!res.ok) {
    //   throw new Error(`Shelter not found: ${res.status}`);
    // }
    // return res.json() as Promise<ShelterResponse>;

    // --- MOCK ---
    await delay();
    const shelters = getShelters();
    const shelter = shelters.find((s) => s.id === id);

    if (!shelter) {
      throw new Error('Shelter not found');
    }

    return shelter;
  },  

  async update(id: string, data: Partial<CreateShelterRequest>): Promise<ShelterResponse> {
  // --- REAL FETCH (remove when backend is ready) ---
  // const res = await fetch(`${BASE_URL}/shelters/${id}`, {
  //   method: 'PATCH',
  //   headers: {
  //     'Content-Type': 'application/json',
  //     // Authorization: `Bearer ${token}`
  //   },
  //   body: JSON.stringify(data),
  // });
  //
  // if (!res.ok) {
  //   const err = await res.json().catch(() => ({}));
  //   throw new Error(err?.message ?? `Update shelter failed: ${res.status}`);
  // }
  //
  // return res.json() as Promise<ShelterResponse>;

  // --- MOCK ---
    await delay();
    const shelters = getShelters();
    const index = shelters.findIndex((s) => s.id === id); 

    if (index === -1) {
      throw new Error('Shelter not found');
    }

    const updatedShelter = { ...shelters[index], ...data };
    shelters[index] = updatedShelter;
    saveShelters(shelters);
    return updatedShelter;
  },

  async create(data: CreateShelterRequest): Promise<ShelterResponse> {

    // --- REAL FETCH (remove the // below when backend is ready) ---

    // --- MOCK ---
    await delay();
    const shelters = getShelters();

    const newShelter: ShelterResponse = {
      id: crypto.randomUUID(),
      ...data,
    };

    saveShelters([...shelters, newShelter]);
    return newShelter;
  },

};