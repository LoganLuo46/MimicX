// src/services/relationAPI.ts
import { axiosInstance } from './http';

/** 关注用户 */
export async function follow(userId: string | number): Promise<void> {
  await axiosInstance.post(`/follow/${userId}`);
}

/** 取消关注用户 */
export async function unfollow(userId: string | number): Promise<void> {
  await axiosInstance.post(`/unfollow/${userId}`);
}

/** 获取关注列表 */
export async function getFollowingList(): Promise<string[]> {
  const { data } = await axiosInstance.get<{ following: string[] }>('/following');
  return data.following;
}

/** 检查是否已关注用户 */
export async function isFollowing(userId: string | number): Promise<boolean> {
  const { data } = await axiosInstance.get<{ is_following: boolean }>(`/following/${userId}`);
  return data.is_following;
}

/** 拉黑用户 */
export async function block(userId: string | number): Promise<void> {
  await axiosInstance.post(`/block/${userId}`);
}

/** 取消拉黑用户 */
export async function unblock(userId: string | number): Promise<void> {
  await axiosInstance.post(`/block/unblock/${userId}`);
}

/** 获取拉黑列表 */
export async function getBlockedList(): Promise<string[]> {
  const { data } = await axiosInstance.get<{ blocked_users: { blocked_id: string }[] }>('/block/blocked');
  return data.blocked_users.map(b => b.blocked_id);
}

/** 检查是否已拉黑用户 */
export async function isBlocked(userId: string | number): Promise<boolean> {
  const { data } = await axiosInstance.get<{ is_blocked: boolean }>(`/block/check/${userId}`);
  return data.is_blocked;
}
