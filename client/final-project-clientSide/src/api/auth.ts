import type { RegisterRequest, RegisterResponse, LoginRequest, LoginResponse } from '../types';
import api from './axiosInstance';

export const authApi = {
  async register(data: RegisterRequest): Promise<RegisterResponse> {
    const res = await api.post<RegisterResponse>('/auth/register', data);
    return res.data;
  },

  async login(data: LoginRequest): Promise<LoginResponse> {
    const res = await api.post<LoginResponse>('/auth/login', data);
    console.log(res.data);
    return res.data;
  },

  async logout(): Promise<void> {
    await api.post('/auth/logout');
  },
};
