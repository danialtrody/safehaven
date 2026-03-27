
import type { Contributor, ContributorsListResponse, CreatePledgeRequest, PaginatedPledgesResponse, PledgeResponse, PledgesListResponse, PledgesParams, PledgeStatus, PledgeStatusResponse } from '../types';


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

  async getSelf(shelterId: string, params?: PledgesParams): Promise<PaginatedPledgesResponse> {
    const res = await api.get<PaginatedPledgesResponse>(`/shelters/${shelterId}/pledges/self`, { params });
    return res.data;
  },

  async getAllForManager(shelterId: string, params?: PledgesParams): Promise<PaginatedPledgesResponse> {
    const res = await api.get<PaginatedPledgesResponse>(`/manager/shelters/${shelterId}/pledges`, { params });
    return res.data;
  },


  async getContributors(): Promise<Contributor[]> {
    const res = await api.get<ContributorsListResponse>('/manager/pledges/contributors');
    return res.data.contributors;
  },

  async updateStatus(
    shelterId: string,
    needId: string,
    pledgeId: string,
    status: PledgeStatus
  ): Promise<PledgeStatusResponse> {
    const res = await api.patch<PledgeStatusResponse>(
      `/shelters/${shelterId}/needs/${needId}/pledges/${pledgeId}/status`,
      { status }
    );
    return res.data;

  },
};

