import request from './request';

export interface ClubItem {
  id: string;
  name: string;
  description: string | null;
  logo: string;
  category: string;
  president_id: string;
  created_at: string;
}

export interface ClubCreateParams {
  name: string;
  description?: string;
  category: string;
}

export interface ClubUpdateParams {
  name?: string;
  description?: string;
  logo?: string;
  category?: string;
}

/** 获取社团列表 */
export const getClubsApi = (params?: { skip?: number; limit?: number }) => {
  return request.get<ClubItem[]>('/clubs/', { params });
};

/** 获取社团详情 */
export const getClubApi = (clubId: string) => {
  return request.get<ClubItem>(`/clubs/${clubId}`);
};

/** 创建社团 */
export const createClubApi = (data: ClubCreateParams) => {
  return request.post<ClubItem>('/clubs/', data);
};

/** 更新社团 */
export const updateClubApi = (clubId: string, data: ClubUpdateParams) => {
  return request.put<ClubItem>(`/clubs/${clubId}`, data);
};