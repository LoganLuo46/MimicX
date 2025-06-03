// src/components/TweetCard.tsx
import React from 'react';
import type { Tweet } from '../services/tweetAPI';
import styles from './TweetCard.module.css';
import { useNavigate } from 'react-router-dom';

interface TweetCardProps {
  tweet: Tweet;
  className?: string;
  onAuthorClick?: () => void;
}

export function TweetCard({ tweet, className = '', onAuthorClick }: TweetCardProps) {
  const navigate = useNavigate();
  const formattedDate = new Date(tweet.createdAt).toLocaleString();

  return (
    <article className={`bg-white rounded-xl shadow p-5 mb-6 ${className}`}>
      <header className="flex items-center mb-2">
        <div>
          <h3
            className={`font-bold text-lg text-blue-700 cursor-pointer`}
            onClick={onAuthorClick}
          >
            {tweet.author.nickname}
          </h3>
          <time className="text-xs text-gray-400 ml-2" dateTime={tweet.createdAt}>
            {formattedDate}
          </time>
        </div>
      </header>
      <div className="text-gray-800 text-base mb-4">{tweet.content}</div>
      <div className="flex gap-4">
        <button
          className="text-blue-600 hover:underline font-semibold"
          onClick={() => navigate(`/reply/${tweet.id}`)}
        >
          Reply
        </button>
        <button
          className="text-green-600 hover:underline font-semibold"
          onClick={() => navigate(`/tweet/${tweet.id}/replies`)}
        >
          View Replies
        </button>
      </div>
    </article>
  );
}
