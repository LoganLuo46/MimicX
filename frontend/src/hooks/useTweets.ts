import { useState, useEffect } from 'react';
import { fetchTweetFeed } from '../services/tweetAPI';
import type { Tweet } from '../services/tweetAPI';

interface UseTweetsResult {
  data: Tweet[] | null;
  isLoading: boolean;
  error: Error | null;
  hasMore: boolean;
  currentPage: number;
  loadMore: () => Promise<void>;
  refetch: () => Promise<void>;
}

export function useTweets(): UseTweetsResult {
  const [data, setData] = useState<Tweet[] | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<Error | null>(null);
  const [currentPage, setCurrentPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  const fetchData = async (page: number = 1) => {
    try {
      setIsLoading(true);
      setError(null);
      const response = await fetchTweetFeed(page);
      if (page === 1) {
        setData(response.posts);
      } else {
        setData(prev => prev ? [...prev, ...response.posts] : response.posts);
      }
      setHasMore(response.has_more);
      setCurrentPage(response.current_page);
    } catch (err) {
      setError(err instanceof Error ? err : new Error('Failed to fetch tweets'));
    } finally {
      setIsLoading(false);
    }
  };

  const loadMore = async () => {
    if (!hasMore || isLoading) return;
    await fetchData(currentPage + 1);
  };

  useEffect(() => {
    fetchData(1);
  }, []);

  return {
    data,
    isLoading,
    error,
    hasMore,
    currentPage,
    loadMore,
    refetch: () => fetchData(1),
  };
} 