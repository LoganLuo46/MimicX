// src/components/TweetCard.tsx
import React, { useState } from 'react';
import type { Tweet } from '../services/tweetAPI';
import { useNavigate } from 'react-router-dom';
import { likeTweet, unlikeTweet, retweet, unretweet } from '../services/tweetAPI';   // ★ 新增
import { useAuth } from '../context/AuthContext';

interface TweetCardProps {
  tweet: Tweet;
  className?: string;
  onAuthorClick?: () => void;
}

export function TweetCard({ tweet, className = '', onAuthorClick }: TweetCardProps) {
  const navigate = useNavigate();
  const { loggedIn } = useAuth();
  const { id, content, user_id, user_nickname, username, created_at, like_count, liked_by_me, retweet_count, retweeted_by_me, is_retweet, retweeter_nickname, retweeter_username } = tweet;
  const formattedDate = new Date(created_at).toLocaleString();

  // ★ 本地状态：是否已点赞 & 点赞数
  const [liked, setLiked] = useState<boolean>(liked_by_me ?? false);
  const [likes, setLikes] = useState<number>(like_count ?? 0);
  const [likeLoading, setLikeLoading] = useState(false);
  const [retweeted, setRetweeted] = useState<boolean>(retweeted_by_me ?? false);
  const [retweets, setRetweets] = useState<number>(retweet_count ?? 0);
  const [retweetLoading, setRetweetLoading] = useState(false);

  // ★ 点赞 / 取消赞
  const handleLike = async () => {
    if (likeLoading) return;
    setLikeLoading(true);
    try {
      if (liked) {
        const newCount = await unlikeTweet(id);
        setLikes(newCount);
        setLiked(false);
      } else {
        const newCount = await likeTweet(id);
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
        const { retweet_count } = await unretweet(id);
        setRetweets(retweet_count);
        setRetweeted(false);
      } else {
        const { retweet_count, retweeter_nickname, retweeter_username } = await retweet(id);
        setRetweets(retweet_count);
        setRetweeted(true);
        // Update the tweet object with retweeter information
        tweet.retweeter_nickname = retweeter_nickname;
        tweet.retweeter_username = retweeter_username;
      }
    } catch (e) {
      console.error('Retweet error', e);
    }
  };

  return (
    <div className={`bg-white rounded-lg shadow p-4 ${className}`}>
      {is_retweet && (
        <div className="text-sm text-gray-500 mb-2 flex items-center">
          <svg className="w-4 h-4 mr-1" fill="currentColor" viewBox="0 0 24 24">
            <path d="M23.77 15.67c-.292-.293-.767-.293-1.06 0l-2.22 2.22V7.65c0-2.068-1.683-3.75-3.75-3.75h-5.85c-.414 0-.75.336-.75.75s.336.75.75.75h5.85c1.24 0 2.25 1.01 2.25 2.25v10.24l-2.22-2.22c-.293-.293-.768-.293-1.06 0s-.294.768 0 1.06l3.5 3.5c.145.147.337.22.53.22s.383-.072.53-.22l3.5-3.5c.294-.292.294-.767 0-1.06zm-10.66 3.28H7.26c-1.24 0-2.25-1.01-2.25-2.25V6.46l2.22 2.22c.148.147.34.22.532.22s.384-.073.53-.22c.293-.293.293-.768 0-1.06l-3.5-3.5c-.293-.294-.768-.294-1.06 0l-3.5 3.5c-.294.292-.294.767 0 1.06s.767.293 1.06 0l2.22-2.22V16.7c0 2.068 1.683 3.75 3.75 3.75h5.85c.414 0 .75-.336.75-.75s-.336-.75-.75-.75z"/>
          </svg>
          <span>
            {retweeter_nickname} (@{retweeter_username}) retweeted from {user_nickname} (@{username})
          </span>
        </div>
      )}
      <div className="flex items-start space-x-3">
        <div className="flex-shrink-0">
          <div className="w-10 h-10 rounded-full bg-gray-300"></div>
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center space-x-1">
            <button
              onClick={onAuthorClick}
              className="font-bold text-gray-900 hover:underline"
            >
              {user_nickname}
            </button>
            <span className="text-gray-500">@{username}</span>
            <span className="text-gray-500">·</span>
            <span className="text-gray-500">
              {new Date(created_at).toLocaleDateString()}
            </span>
          </div>
          <p className="mt-1 text-gray-900">{content}</p>
          <div className="mt-2 flex items-center space-x-4">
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
              onClick={() => navigate(`/reply/${id}`)}
            >
              Reply
            </button>
            <button
              className="text-green-600 hover:underline font-semibold"
              onClick={() => {
                if (!loggedIn) {
                  navigate('/login');
                  return;
                }
                if (window.location.pathname !== `/tweet/${id}/replies`) {
                  navigate(`/tweet/${id}/replies`);
                }
              }}
            >
              View Replies
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
