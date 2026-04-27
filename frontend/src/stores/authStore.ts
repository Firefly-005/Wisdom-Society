import { create } from 'zustand';
import { loginApi, registerApi, getCurrentUserApi } from '../api/auth';
import type { LoginParams, RegisterParams, UserInfo } from '../api/auth';

interface AuthState {
  user: UserInfo | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
  login: (params: LoginParams) => Promise<void>;
  register: (params: RegisterParams) => Promise<void>;
  logout: () => void;
  fetchCurrentUser: () => Promise<void>;
  initAuth: () => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),
  loading: false,

  login: async (params) => {
    set({ loading: true });
    try {
      const res = await loginApi(params);
      const { access_token } = res as unknown as { access_token: string; token_type: string };
      localStorage.setItem('token', access_token);
      set({ token: access_token, isAuthenticated: true });
      // 登录成功后获取用户信息
      await get().fetchCurrentUser();
    } finally {
      set({ loading: false });
    }
  },

  register: async (params) => {
    set({ loading: true });
    try {
      await registerApi(params);
    } finally {
      set({ loading: false });
    }
  },

  logout: () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    set({ user: null, token: null, isAuthenticated: false });
    window.location.href = '/login';
  },

  fetchCurrentUser: async () => {
    try {
      const user = await getCurrentUserApi() as unknown as UserInfo;
      localStorage.setItem('user', JSON.stringify(user));
      set({ user });
    } catch {
      // Token无效时清除
      localStorage.removeItem('token');
      set({ user: null, token: null, isAuthenticated: false });
    }
  },

  initAuth: () => {
    const token = localStorage.getItem('token');
    const userStr = localStorage.getItem('user');
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr);
        set({ token, user, isAuthenticated: true });
      } catch {
        localStorage.removeItem('token');
        localStorage.removeItem('user');
      }
    }
  },
}));