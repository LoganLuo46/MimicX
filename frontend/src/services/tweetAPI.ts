import { axiosInstance } from './http';

export interface Tweet {
  id: string;
  user_id: string;
  content: string;
  timestamp: string;
}

export interface Comment {
  id: string;
  user_id: string;
  post_id: string;
  content: string;
  timestamp: string;
}

interface CreateTweetResponse {
  message: string;
  post: Tweet;
}

/** 创建 Tweet */
export async function createTweet(content: string): Promise<Tweet> {
  const res = await axiosInstance.post<CreateTweetResponse>('/tweet', { content });
  return res.data.post;
}

/** 删除 Tweet */
export async function deleteTweet(tweetId: string | number): Promise<void> {
  await axiosInstance.delete(`/tweet/${tweetId}`);
}

/** 拉取 Tweet feed（分页） */
export async function fetchTweetFeed(page = 1): Promise<Tweet[]> {
  const res = await axiosInstance.get<{ posts: Tweet[] }>(`/feed`, {
    params: { page }
  });
  return res.data.posts;
}

/** 刷新 Tweet feed（翻页加载） */
export async function refreshTweetFeed(): Promise<Tweet[]> {
  const res = await axiosInstance.get<{ posts: Tweet[] }>('/feed/refresh');
  return res.data.posts;
}

/** 获取某 Tweet 的所有评论 */
export async function fetchCommentsByPostId(postId: string): Promise<Comment[]> {
  const res = await axiosInstance.get<Comment[]>(`/posts/${postId}/comments`);
  return res.data;
}

/** 发布评论 */
export async function createComment(postId: string, content: string): Promise<Comment> {
  const res = await axiosInstance.post<Comment>(`/posts/${postId}/comments`, { content });
  return res.data;
}
