import type { PledgeResponse, PledgesListResponse } from '../types';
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
  ): Promise<PledgeResponse[]> {
    const res = await api.post<PledgesListResponse>(
      `/shelters/${shelterId}/needs/${needId}/pledges`,
      data
    );
    return res.data.pledges;
  },
};
