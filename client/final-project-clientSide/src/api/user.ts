import type { UpdateProfileRequest, UpdateProfileResponse } from '../types';
import api from './axiosInstance';

export const userApi = {
  /** PATCH /users/self — body should only include changed fields. */
  async patchSelf(data: UpdateProfileRequest): Promise<UpdateProfileResponse> {
    const res = await api.patch<UpdateProfileResponse>('/users/self', data);
    return res.data;
  },
};
