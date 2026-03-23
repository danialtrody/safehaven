import type { CreateShelterRequest, ShelterResponse } from '../types';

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
  async create(data: CreateShelterRequest): Promise<ShelterResponse> {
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
