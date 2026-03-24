import type { RegisterRequest, RegisterResponse, LoginRequest, LoginResponse } from '../types';
import api from './axiosInstance';

/** Matches server `UpdateProfileResponseDTO` — merge into session for role / is_blocked / no_show_count */
interface UpdateProfileApiResponse {
  id: string;
  full_name: string;
  phone_number: string;
}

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

  async updateUser(
    data: Partial<{ full_name: string; phone_number: string; password: string }>,
  ): Promise<Partial<LoginResponse>> {
    const body: Record<string, string> = {};
    if (data.full_name !== undefined) body.full_name = data.full_name;
    if (data.phone_number !== undefined) {
      body.phone_number = data.phone_number.replace(/^\+/, '');
    }
    if (data.password !== undefined && data.password.length > 0) {
      body.password = data.password;
    }

    const res = await api.patch<UpdateProfileApiResponse>('/users/self', body);

    return {
      id: String(res.data.id),
      full_name: res.data.full_name,
      phone_number: res.data.phone_number,
    };
  },
};
