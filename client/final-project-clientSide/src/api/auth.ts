import type { RegisterRequest, RegisterResponse, LoginRequest, LoginResponse, ShelterResponse } from '../types';

// const BASE_URL = import.meta.env.VITE_API_BASE_URL;

// ── Fake in-browser database (remove when backend is ready) ──

interface StoredUser extends RegisterResponse {
  password: string;
  is_blocked: boolean;
  shelter_id?: string;
}

function getUsers(): StoredUser[] {
  try {
    return JSON.parse(localStorage.getItem('fake_users') ?? '[]');
  } catch {
    return [];
  }
}

function saveUsers(users: StoredUser[]) {
  localStorage.setItem('fake_users', JSON.stringify(users));
}

function delay(ms = 500) {
  return new Promise((res) => setTimeout(res, ms));
}

// ── Auth API ─────────────────────────────────────────────────

export const authApi = {

  async register(data: RegisterRequest): Promise<RegisterResponse> {

    // --- REAL FETCH (remove the // below when backend is ready) ---
    // const res = await fetch(`${BASE_URL}/auth/register`, {
    //   method: 'POST',
    //   headers: { 'Content-Type': 'application/json' },
    //   body: JSON.stringify(data),
    // });
    // if (!res.ok) {
    //   const err = await res.json().catch(() => ({}));
    //   throw new Error(err?.message ?? `Register failed: ${res.status}`);
    // }
    // return res.json() as Promise<RegisterResponse>;

    // --- MOCK ---
    await delay();
    const users = getUsers();

    if (users.some((u) => u.phone_number === data.phone_number)) {
      throw new Error('Phone number already registered');
    }

    const newUser: StoredUser = {
      id: crypto.randomUUID(),
      full_name: data.full_name,
      phone_number: data.phone_number,
      role: data.role,
      password: data.password,
      is_blocked: false,
      no_show_count: 0,
    };

    if (data.shelter) {
      const shelters: ShelterResponse[] = JSON.parse(localStorage.getItem('fake_shelters') ?? '[]');
      // כשיש באק זה משתנה
      //   shelter_id כשיש באק משתמש נרשם בלי 
      const shelterId = crypto.randomUUID();
      const newShelter: ShelterResponse = { id: shelterId, ...data.shelter };
      localStorage.setItem('fake_shelters', JSON.stringify([...shelters, newShelter]));
      newUser.shelter_id = shelterId;
    }

    saveUsers([...users, newUser]);

    const { password: _, ...response } = newUser;
    return response;
  },

  async login(data: LoginRequest): Promise<LoginResponse> {

    // --- REAL FETCH (remove the // below when backend is ready) ---
    // const res = await fetch(`${BASE_URL}/auth/login`, {
    //   method: 'POST',
    //   headers: { 'Content-Type': 'application/json' },
    //   body: JSON.stringify(data),
    // });
    // if (!res.ok) {
    //   const err = await res.json().catch(() => ({}));
    //   throw new Error(err?.message ?? `Login failed: ${res.status}`);
    // }
    // return res.json() as Promise<LoginResponse>;

    // --- MOCK ---
    await delay();
    const users = getUsers();

    const user = users.find((u) => u.phone_number === data.phone_number);
    if (!user) throw new Error('Phone number not found');
    if (user.password !== data.password) throw new Error('Incorrect password');

    const { password: _, ...response } = user;
    return response;
  },
};
