import type { PledgeResponse } from '../types';
import api from './axiosInstance';

export interface CreatePledgeRequest {
  quantity: number;
  deadline: string;
}

export const pledgeApi = {
  async create(
    shelterId: string,
    needId: string,
    data: CreatePledgeRequest
  ): Promise<PledgeResponse> {
    const res = await api.post<PledgeResponse>(
      `/shelters/${shelterId}/needs/${needId}/pledges`,
      data
    );
    return res.data;
  },
};
