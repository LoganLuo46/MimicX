export interface Tweet {
    id: string;
    user_id: string;
    content: string;
    timestamp: string;
    like_count: number;
    liked_by_me: boolean;
    retweet_count: number;
    retweeted_by_me: boolean;
}
export interface Comment {
    id: string;
    user_id: string;
    post_id: string;
    content: string;
    timestamp: string;
}
/** 创建 Tweet */
export declare function createTweet(content: string): Promise<Tweet>;
/** 删除 Tweet */
export declare function deleteTweet(tweetId: string | number): Promise<void>;
/** 拉取 Tweet feed（分页） */
export declare function fetchTweetFeed(page?: number): Promise<Tweet[]>;
/** 刷新 Tweet feed（翻页加载） */
export declare function refreshTweetFeed(): Promise<Tweet[]>;
/** 获取某 Tweet 的所有评论 */
export declare function fetchCommentsByPostId(postId: string): Promise<Comment[]>;
/** 发布评论 */
export declare function createComment(postId: string, content: string): Promise<Comment>;
/** 点赞 Tweet */
export declare function likeTweet(tweetId: string | number): Promise<number>;
/** 取消点赞 Tweet */
export declare function unlikeTweet(tweetId: string | number): Promise<number>;
/** 转发 */
export declare function retweet(postId: string | number): Promise<{
    retweet_count: number;
    retweeted: boolean;
}>;
/** 取消转发 */
export declare function unretweet(postId: string | number): Promise<{
    retweet_count: number;
    retweeted: boolean;
}>;
