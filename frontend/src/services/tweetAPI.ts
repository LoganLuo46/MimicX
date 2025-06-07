import { axiosInstance } from './http';

export interface Tweet {
  id: string;
  user_id: string;
  content: string;
  created_at: string;
  like_count: number;
  liked_by_me: boolean;
  retweet_count: number;
  retweeted_by_me: boolean;
  user_nickname: string;
  username: string;
  is_retweet?: boolean;
  retweeter_id?: string;
  retweeter_nickname?: string;
  retweeter_username?: string;
  retweet_created_at?: string;
}

export interface Comment {
  id: string;
  user_id: string;
  post_id: string;
  content: string;
  timestamp: string;
  username: string;
  user_nickname?: string;
}

interface CreateTweetResponse {
  message: string;
  post: Tweet;
}

interface FeedResponse {
  posts: Tweet[];
  has_more: boolean;
  total: number;
  current_page: number;
  next_page: number | null;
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
export async function fetchTweetFeed(page: number = 1): Promise<FeedResponse> {
  const { data } = await axiosInstance.get<FeedResponse>(`/feed?page=${page}`);
  return data;
}

/** 获取单个 Tweet */
export async function fetchTweetById(tweetId: string): Promise<Tweet> {
  const res = await axiosInstance.get<Tweet>(`/tweet/${tweetId}`);
  return res.data;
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

/** 点赞 Tweet */
export async function likeTweet(tweetId: string | number): Promise<number> {
  const { data } = await axiosInstance.post<{ like_count: number }>(`/like/${tweetId}`);
  return data.like_count;              // 返回最新点赞数
}

/** 取消点赞 Tweet */
export async function unlikeTweet(tweetId: string | number): Promise<number> {
  const { data } = await axiosInstance.delete<{ like_count: number }>(`/like/${tweetId}`);
  return data.like_count;
}

/** 转发 */
export async function retweet(postId: string | number) {
  const { data } = await axiosInstance.post<{
    retweet_count: number;
    retweeted: boolean;
    retweeter_id: string;
    retweeter_nickname: string;
    retweeter_username: string;
  }>(`/retweet/${postId}`);
  return data;
}

/** 取消转发 */
export async function unretweet(postId: string | number) {
  const { data } = await axiosInstance.delete<{
    retweet_count: number;
    retweeted: boolean;
  }>(`/retweet/${postId}`);
  return data;
}

export async function fetchUserTweets(userId: string, page: number = 1): Promise<FeedResponse> {
  const { data } = await axiosInstance.get<FeedResponse>(`/user/${userId}/tweets?page=${page}`);
  return data;
}