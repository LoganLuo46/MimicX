import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { fetchTweetById, createComment } from '../services/tweetAPI';
import type { Tweet } from '../services/tweetAPI';
import { TweetCard } from '../components/TweetCard';

interface ReplyForm {
  content: string;
}

export function ReplyTweet() {
  const { tweetId } = useParams<{ tweetId: string }>();
  const navigate = useNavigate();
  const [tweet, setTweet] = useState<Tweet | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { register, handleSubmit, formState: { errors } } = useForm<ReplyForm>();
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    async function loadTweet() {
      if (!tweetId) return;
      try {
        setLoading(true);
        setError(null);
        const tweetData = await fetchTweetById(tweetId);
        setTweet(tweetData);
      } catch (err) {
        setError('Failed to load tweet');
        console.error('Error loading tweet:', err);
      } finally {
        setLoading(false);
      }
    }
    loadTweet();
  }, [tweetId]);

  const onSubmit = async (data: ReplyForm) => {
    if (!tweetId) return;
    try {
      setIsSubmitting(true);
      setError(null);
      await createComment(tweetId, data.content);
      navigate(`/tweet/${tweetId}/replies`, { replace: true });
    } catch (err) {
      setError('Failed to post reply');
      console.error('Error posting reply:', err);
    } finally {
      setIsSubmitting(false);
    }
  };

  if (loading) return <div>Loading...</div>;
  if (error) return <div className="text-red-500">{error}</div>;
  if (!tweet) return <div>Tweet not found.</div>;

  return (
    <div className="max-w-xl mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Reply to Tweet</h1>
      <TweetCard tweet={tweet} />
      <form onSubmit={handleSubmit(onSubmit)} className="mt-6 space-y-4">
        <textarea
          {...register('content', { required: 'Reply cannot be empty' })}
          className="w-full min-h-[80px] p-2 border rounded"
          placeholder="Write your reply..."
        />
        {errors.content && <p className="text-red-500 text-sm">{errors.content.message}</p>}
        {error && <p className="text-red-500 text-sm">{error}</p>}
        <button
          type="submit"
          className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          disabled={isSubmitting}
        >
          {isSubmitting ? 'Replying...' : 'Reply'}
        </button>
      </form>
    </div>
  );
} 