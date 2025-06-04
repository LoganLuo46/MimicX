import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { fetchTweetFeed, createComment } from '../services/tweetAPI';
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
  const { register, handleSubmit, formState: { errors } } = useForm<ReplyForm>();
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    async function loadTweet() {
      setLoading(true);
      const tweets = await fetchTweetFeed();
      const found = tweets.find(t => t.id === tweetId);
      setTweet(found || null);
      setLoading(false);
    }
    loadTweet();
  }, [tweetId]);

  const onSubmit = async (data: ReplyForm) => {
    if (!tweetId) return;
    setIsSubmitting(true);
    await createComment(tweetId, data.content);
    setIsSubmitting(false);
    setTimeout(() => {
      navigate(`/tweet/${tweetId}/replies`, { replace: true });
    }, 100);
  };

  if (loading) return <div>Loading...</div>;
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