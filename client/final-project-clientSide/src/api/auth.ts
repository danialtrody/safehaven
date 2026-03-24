import type { RegisterRequest, RegisterResponse, LoginRequest, LoginResponse } from '../types';
import api from './axiosInstance';


export const authApi = {
  async register(data: RegisterRequest): Promise<RegisterResponse> {
    const res = await api.post<RegisterResponse>('/auth/register', data);
    return res.data;
  },

  async login(data: LoginRequest): Promise<LoginResponse> {
    const res = await api.post<LoginResponse>('/auth/login', data);
    return res.data;
  },

  async logout(): Promise<void> {
    await api.post('/auth/logout');
  },

  // async updateUser(
  //   data: Partial<{ full_name: string; phone_number: string; password: string }>,
  // ): Promise<LoginResponse> {
  //   await delay();
  //   const userId = getSessionUserId();
  //   const users = getUsers();
  //   const userIndex = users.findIndex((u) => u.id === userId);
  //   if (userIndex === -1) throw new Error('User not found');

  //   const current = users[userIndex];
  //   if (
  //     data.phone_number !== undefined &&
  //     data.phone_number !== current.phone_number &&
  //     users.some((u) => u.phone_number === data.phone_number && u.id !== userId)
  //   ) {
  //     throw new Error('Phone number already in use');
  //   }

  //   const next: StoredUser = {
  //     ...current,
  //     full_name: data.full_name ?? current.full_name,
  //     phone_number: data.phone_number ?? current.phone_number,
  //     ...(data.password ? { password: data.password } : {}),
  //   };

  //   const copy = [...users];
  //   copy[userIndex] = next;
  //   saveUsers(copy);

  //   const { password: _, ...response } = next;
  //   return response as LoginResponse;
  // },
};
