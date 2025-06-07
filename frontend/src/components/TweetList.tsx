// src/components/TweetList.tsx
import React, { useEffect, useRef, useCallback } from 'react';
import { useTweets } from '../hooks/useTweets';
import { Spinner } from './Spinner';
import { ErrorFallback } from './ErrorFallback';
import { TweetCard } from './TweetCard';
import { useNavigate } from 'react-router-dom';

export function TweetList() {
  const { data: tweets, isLoading, error, hasMore, loadMore, refetch } = useTweets();
  const navigate = useNavigate();
  const observer = useRef<IntersectionObserver | null>(null);

  const lastTweetElementRef = useCallback((node: HTMLDivElement) => {
    if (isLoading) return;
    if (observer.current) observer.current.disconnect();
    observer.current = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting && hasMore) {
        loadMore();
      }
    });
    if (node) observer.current.observe(node);
  }, [isLoading, hasMore, loadMore]);

  if (isLoading && !tweets) {
    return <Spinner size="large" className="my-8" />;
  }

  if (error) {
    return <ErrorFallback error={error} onRetry={refetch} className="my-8" />;
  }

  if (!tweets?.length) {
    return (
      <div className="text-center text-gray-500 my-8">
        No tweets to display
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      {tweets.map((tweet, index) => (
        <div
          key={tweet.id}
          ref={index === tweets.length - 1 ? lastTweetElementRef : undefined}
        >
          <TweetCard
            tweet={tweet}
            onAuthorClick={() => navigate(`/profile/${tweet.user_id}`)}
          />
        </div>
      ))}
      {isLoading && (
        <div className="flex justify-center my-4">
          <Spinner size="small" />
        </div>
      )}
    </div>
  );
}
