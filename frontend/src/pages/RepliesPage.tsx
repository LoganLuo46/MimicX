import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, useLocation } from 'react-router-dom';
import { fetchTweetFeed, fetchCommentsByPostId } from '../services/tweetAPI';
import type { Tweet, Comment } from '../services/tweetAPI';
import { TweetCard } from '../components/TweetCard';

export function RepliesPage() {
  const { tweetId } = useParams<{ tweetId: string }>();
  const [tweet, setTweet] = useState<Tweet | null>(null);
  const [replies, setReplies] = useState<Comment[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    async function loadData() {
      setLoading(true);
      const tweets = await fetchTweetFeed();
      const found = tweets.find(t => t.id === tweetId);
      setTweet(found || null);
      const replyList = await fetchCommentsByPostId(tweetId || '');
      setReplies(replyList);
      setLoading(false);
      console.log('Replies for tweetId', tweetId, replyList);
    }
    loadData();
  }, [tweetId, location.key]);

  if (loading) return <div>Loading...</div>;
  if (!tweet) return <div>Tweet not found.</div>;

  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center py-10">
      <div className="w-full max-w-xl bg-white rounded-xl shadow p-8">
        <h1 className="text-2xl font-bold mb-4">Replies</h1>
        <TweetCard tweet={tweet} />
        <h2 className="text-lg font-semibold mt-6 mb-2">All Replies</h2>
        {replies.length === 0 ? (
          <div className="text-gray-500">No replies yet.</div>
        ) : (
          <ul className="space-y-4">
            {replies.map(reply => (
              <li key={reply.id} className="border rounded p-3 bg-gray-50">
                <div className="font-semibold">{reply.user_id}</div>
                <div className="text-xs text-gray-500 mb-1">
                  {new Date(reply.timestamp).toLocaleString()}
                </div>
                <div>{reply.content}</div>
              </li>
            ))}
          </ul>
        )}
        <button
          className="mt-6 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          onClick={() => navigate(-1)}
        >
          Back
        </button>
      </div>
    </div>
  );
} 