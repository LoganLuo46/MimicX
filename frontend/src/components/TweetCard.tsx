// src/components/TweetCard.tsx
import React, { useState } from 'react';
import type { Tweet } from '../services/tweetAPI';
import styles from './TweetCard.module.css';
import { useNavigate } from 'react-router-dom';
import { likeTweet, unlikeTweet, retweet, unretweet } from '../services/tweetAPI';   // ★ 新增

interface TweetCardProps {
  tweet: Tweet;
  className?: string;
  onAuthorClick?: () => void;
}

export function TweetCard({ tweet, className = '', onAuthorClick }: TweetCardProps) {
  const navigate = useNavigate();
  const formattedDate = new Date(tweet.created_at).toLocaleString();

  // ★ 本地状态：是否已点赞 & 点赞数
  const [liked, setLiked] = useState<boolean>(tweet.liked_by_me ?? false);
  const [likes, setLikes] = useState<number>(tweet.like_count ?? 0);
  const [likeLoading, setLikeLoading] = useState(false);
  const [retweeted, setRetweeted] = useState<boolean>(tweet.retweeted_by_me ?? false);
  const [retweets, setRetweets] = useState<number>(tweet.retweet_count ?? 0);
  const [retweetLoading, setRetweetLoading] = useState(false);

  // ★ 点赞 / 取消赞
  const handleLike = async () => {
    if (likeLoading) return;
    setLikeLoading(true);
    try {
      if (liked) {
        const newCount = await unlikeTweet(tweet.id);
        setLikes(newCount);
        setLiked(false);
      } else {
        const newCount = await likeTweet(tweet.id);
        setLikes(newCount);
        setLiked(true);
      }
    } catch (err) {
      console.error('Like error:', err);
    } finally {
      setLikeLoading(false);
    }
  };
  const handleRetweet = async () => {
    try {
      if (retweeted) {
        const { retweet_count } = await unretweet(tweet.id);
        setRetweets(retweet_count);
        setRetweeted(false);
      } else {
        const { retweet_count } = await retweet(tweet.id);
        setRetweets(retweet_count);
        setRetweeted(true);
      }
    } catch (e) {
      console.error('Retweet error', e);
    }
  };

  return (
    <article className={`bg-white rounded-xl shadow p-5 mb-6 ${className}`}>
      <header className="flex items-center mb-2">
        <div>
          <h3
            className={`font-bold text-lg text-blue-700 cursor-pointer`}
            onClick={onAuthorClick}
          >
            {tweet.user_nickname || tweet.username}
          </h3>
          <time className="text-xs text-gray-400 ml-2" dateTime={tweet.created_at}>
            {formattedDate}
          </time>
        </div>
      </header>

      <div className="text-gray-800 text-base mb-4">{tweet.content}</div>

      <div className="flex gap-4">
        {/* ★ 新增点赞按钮 */}
        <button
          className={`font-semibold ${liked ? 'text-red-600' : 'text-gray-600'} hover:underline`}
          onClick={handleLike}
          disabled={likeLoading}
        >
          {liked ? '❤️' : '🤍'} {likes}
        </button>
        <button
          className={`font-semibold ${retweeted ? 'text-green-600' : 'text-gray-600'} hover:underline`}
          onClick={handleRetweet}
          disabled={retweetLoading}
        >
          {retweeted ? '🔁' : '↩️'} {retweets}
        </button>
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
