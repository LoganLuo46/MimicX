import { axiosInstance } from './http';
import { jwtDecode } from 'jwt-decode';

export interface User {
  id: string;
  username: string;
  nickname?: string;
  bio?: string;
  avatar?: string;
  profile_picture_url?: string;
  password?: string;
}

export interface SignupInfo {
  username: string;
  password: string;
  nickname?: string;
}

export interface Credentials {
  username: string;
  password: string;
}

export interface UpdateProfileData {
  username?: string;
  nickname?: string;
  bio?: string;
  profile_picture_url?: string;
  password?: {
    current_password: string;
    new_password: string;
  };
}

type JWTPayload = {
  sub?: string;
  identity?: string;
  user_id?: string;
  exp?: number;
};

/** 注册 */
export async function signup(info: SignupInfo): Promise<void> {
  const payload = {
    username: info.username,
    password: info.password,
    ...(info.nickname ? { nickname: info.nickname } : {}),
  };
  try {
    await axiosInstance.post('/register', payload);
  } catch (err: any) {
    const msg = err?.response?.data?.error ?? err.message;
    throw new Error(msg);
  }
}

/** 登录 */
export async function login(creds: Credentials): Promise<{ token: string }> {
  const res = await axiosInstance.post<{ access_token: string }>('/login', creds);
  const token = res.data.access_token;
  sessionStorage.setItem('token', token);
  return { token };
}

/** 登出 */
export async function logout(): Promise<void> {
  await axiosInstance.post('/logout');
  sessionStorage.removeItem('token');
}

/** 获取当前用户 ID（从 token） */
export function getCurrentUserId(): string | null {
  const token = sessionStorage.getItem('token');
  if (!token) return null;
  try {
    const payload: JWTPayload = jwtDecode(token);
    if (payload.exp && payload.exp * 1000 < Date.now()) {
      sessionStorage.removeItem('token');
      return null;
    }
    return payload.sub || payload.identity || payload.user_id || null;
  } catch {
    return null;
  }
}

/** 获取任意用户信息（用于访问别人） */
export async function fetchUser(id: string): Promise<User> {
  const { data } = await axiosInstance.get<User>(`/users/profile/${id}`);
  return data;
}

/** 获取当前用户自己的 profile */
export async function fetchCurrentUserProfile(): Promise<User> {
  const { data } = await axiosInstance.get<User>('/users/profile');
  return data;
}

/** 更新自己的 profile 信息 */
export async function updateProfile(fields: UpdateProfileData): Promise<void> {
  await axiosInstance.put('/users/profile', fields);
}

/** 搜索用户 */
export async function searchUsers(keyword: string): Promise<User[]> {
  const { data } = await axiosInstance.get<User[]>(`/users/search`, {
    params: { keyword }
  });
  return data;
}

