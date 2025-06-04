import type { Tweet } from '../services/tweetAPI';
interface UseTweetsResult {
    data: Tweet[] | null;
    isLoading: boolean;
    error: Error | null;
    refetch: () => Promise<void>;
}
export declare function useTweets(): UseTweetsResult;
export {};
