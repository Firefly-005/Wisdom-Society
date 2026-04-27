import request from './request';

export interface LoginParams {
  username: string;
  password: string;
}

export interface RegisterParams {
  username: string;
  email: string;
  password: string;
  full_name: string;
  role: string;
}

export interface UserInfo {
  id: string;
  username: string;
  email: string;
  full_name: string;
  role: string;
}

export interface LoginResult {
  access_token: string;
  token_type: string;
}

/** 登录 */
export const loginApi = (data: LoginParams) => {
  const formData = new FormData();
  formData.append('username', data.username);
  formData.append('password', data.password);
  return request.post<LoginResult>('/auth/login', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
};

/** 注册 */
export const registerApi = (data: RegisterParams) => {
  return request.post<UserInfo>('/auth/register', data);
};

/** 获取当前用户信息 */
export const getCurrentUserApi = () => {
  return request.get<UserInfo>('/auth/me');
};