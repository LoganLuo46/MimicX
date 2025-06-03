// src/components/TweetList.tsx
import React from 'react';
import { useTweets } from '../hooks/useTweets';
import { Spinner } from './Spinner';
import { ErrorFallback } from './ErrorFallback';
import { TweetCard } from './TweetCard';
import { useNavigate } from 'react-router-dom';

export function TweetList() {
  const { data: tweets, isLoading, error, refetch } = useTweets();
  const navigate = useNavigate();

  if (isLoading) {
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
      {tweets.map(tweet => (
        <TweetCard
          key={tweet.id}
          tweet={tweet}
          onAuthorClick={() => navigate(`/profile/${tweet.author.id}`)}
        />
      ))}
    </div>
  );
}
