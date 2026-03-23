import type { RegisterRequest, RegisterResponse, LoginRequest, LoginResponse, ShelterResponse } from '../types';

// const BASE_URL = import.meta.env.VITE_API_BASE_URL;

// ── Fake in-browser database (remove when backend is ready) ──

interface StoredUser extends RegisterResponse {
  password: string;
  is_blocked: boolean;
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

/** Same key as AuthContext — current session user (mock / future JWT cookie). */
const AUTH_USER_STORAGE_KEY = 'auth_user';

function readSessionLoginResponse(): LoginResponse | null {
  try {
    const raw = localStorage.getItem(AUTH_USER_STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as LoginResponse;
  } catch {
    return null;
  }
}

function getSessionUserId(): string {
  const session = readSessionLoginResponse();
  if (!session?.id) throw new Error('Not signed in');
  return session.id;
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

    saveUsers([...users, newUser]);

    if (data.shelter) {
      const shelters: ShelterResponse[] = JSON.parse(localStorage.getItem('fake_shelters') ?? '[]');
      const newShelter: ShelterResponse = { id: crypto.randomUUID(), ...data.shelter };
      localStorage.setItem('fake_shelters', JSON.stringify([...shelters, newShelter]));
    }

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

  async updateUser(
    data: Partial<{ full_name: string; phone_number: string; password: string }>,
  ): Promise<LoginResponse> {
    // --- REAL FETCH (example: server may return only changed fields) ---
    // const res = await fetch(`${BASE_URL}/users/me`, {
    //   method: 'PATCH',
    //   headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
    //   body: JSON.stringify(data),
    // });
    // if (!res.ok) throw new Error(...);
    // const body = (await res.json()) as Partial<LoginResponse>;
    // return body; // AuthContext.updateUser merges: { ...prev, ...patch }

    await delay();
    const userId = getSessionUserId();
    const users = getUsers();
    const userIndex = users.findIndex((u) => u.id === userId);
    if (userIndex === -1) throw new Error('User not found');

    const current = users[userIndex];
    if (
      data.phone_number !== undefined &&
      data.phone_number !== current.phone_number &&
      users.some((u) => u.phone_number === data.phone_number && u.id !== userId)
    ) {
      throw new Error('Phone number already in use');
    }

    const next: StoredUser = {
      ...current,
      full_name: data.full_name ?? current.full_name,
      phone_number: data.phone_number ?? current.phone_number,
      ...(data.password ? { password: data.password } : {}),
    };

    const copy = [...users];
    copy[userIndex] = next;
    saveUsers(copy);

    const { password: _, ...fullResponse } = next;
    return fullResponse;
  },
};
