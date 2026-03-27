import type { Contributor, ContributorsListResponse, CreatePledgeRequest, PaginatedPledgesResponse, PledgeResponse, PledgesListResponse, PledgesParams } from '../types';


import api from './axiosInstance';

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

  async getSelf(shelterId: string, params?: PledgesParams): Promise<PledgeResponse[]> {
    const res = await api.get<PledgesListResponse>(`/shelters/${shelterId}/pledges/self`, { params });
    return res.data.pledges;
  },

  async getAllForManager(shelterId: string, params?: PledgesParams): Promise<PaginatedPledgesResponse> {
    const res = await api.get<PaginatedPledgesResponse>(`/manager/shelters/${shelterId}/pledges`, { params });
    return res.data;
  },

  async getContributors(): Promise<Contributor[]> {
    const res = await api.get<ContributorsListResponse>('/manager/pledges/contributors');
    return res.data.contributors;
  },
};
