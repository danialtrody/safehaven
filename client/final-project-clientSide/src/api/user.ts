import type { BlockUserRequest, Contributor, UpdateProfileRequest, UpdateProfileResponse } from '../types';
import api from './axiosInstance';

export const userApi = {
  /** PATCH /users/self — body should only include changed fields. */
  async patchSelf(data: UpdateProfileRequest): Promise<UpdateProfileResponse> {
    const res = await api.patch<UpdateProfileResponse>('/users/self', data);
    return res.data;
  },

  async blockUser(userId: string, data: BlockUserRequest): Promise<Contributor> {
    const res = await api.patch<Contributor>(`/users/${userId}/block`, data);
    return res.data;
  },
};
