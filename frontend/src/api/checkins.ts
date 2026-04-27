import request from './request';

export interface QRCodeData {
  event_id: string;
  event_title: string;
  checkin_code: string;
  checkin_count: number;
  max_participants: number;
}

export interface CheckinResult {
  success: boolean;
  message: string;
  checkin_id: string;
  checkin_time: string;
  total_checkins: number;
  event_title: string;
}

export interface CheckinHistoryItem {
  checkin_id: string;
  event_id: string;
  event_title: string;
  club_id: string;
  location: string;
  checkin_time: string;
  event_start_time: string;
}

export interface CheckinHistory {
  total: number;
  checkins: CheckinHistoryItem[];
}

/** 获取签到二维码信息（社长/副社长） */
export const getCheckinQRCodeApi = (eventId: string) => {
  return request.get<QRCodeData>(`/checkins/event/${eventId}/qrcode`);
};

/** 二维码签到 */
export const checkinByQRCodeApi = (eventId: string, qrData: string) => {
  return request.post<CheckinResult>('/checkins/qrcode', {
    event_id: eventId,
    qr_data: qrData,
  });
};

/** 签到码签到 */
export const checkinByCodeApi = (eventId: string, checkinCode: string) => {
  return request.post<CheckinResult>('/checkins/code', {
    event_id: eventId,
    checkin_code: checkinCode,
  });
};

/** 获取我的签到历史 */
export const getMyCheckinsApi = (params?: { skip?: number; limit?: number }) => {
  return request.get<CheckinHistory>('/checkins/my-history', { params });
};