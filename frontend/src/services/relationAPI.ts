// src/services/relationAPI.ts
import { axiosInstance } from './http';

export async function follow(userId: string|number) {
  return axiosInstance.post(`/follow/${userId}`);
}
export async function unfollow(userId: string|number) {
  return axiosInstance.post(`/unfollow/${userId}`);
}
export async function block(userId: string|number) {
  return axiosInstance.post(`/block/${userId}`);
}
export async function unblock(userId: string|number) {
  return axiosInstance.post(`/unblock/${userId}`);
}

export async function fetchFollowing(): Promise<number[]> {
  const { data } = await axiosInstance.get<{following:number[]}>('/following');
  return data.following;
}
export async function fetchBlocked(): Promise<number[]> {
  const { data } = await axiosInstance.get<{blocked_users:{blocked_id:number}[]}>('/block/blocked');
  return data.blocked_users.map(b => b.blocked_id);
}
export async function isFollowing(targetId: string|number) {
  const { data } = await axiosInstance.get<{is_following:boolean}>(`/following/${targetId}`);
  return data.is_following;
}
export async function isBlocked(targetId: string|number) {
  const { data } = await axiosInstance.get<{is_blocked:boolean}>(`/block/check/${targetId}`);
  return data.is_blocked;
}
