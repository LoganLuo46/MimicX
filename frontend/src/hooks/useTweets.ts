import { useState, useEffect } from 'react';
import { fetchTweetFeed } from '../services/tweetAPI';
import type { Tweet } from '../services/tweetAPI';

interface UseTweetsResult {
  data: Tweet[] | null;
  isLoading: boolean;
  error: Error | null;
  refetch: () => Promise<void>;
}

export function useTweets(): UseTweetsResult {
  const [data, setData] = useState<Tweet[] | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);

  const fetchData = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const tweets = await fetchTweetFeed();
      setData(tweets);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('Failed to fetch tweets'));
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  return {
    data,
    isLoading,
    error,
    refetch: fetchData,
  };
} 