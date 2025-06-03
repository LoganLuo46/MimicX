import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import styles from './PostTweet.module.css';
import { createTweet } from '../services/tweetAPI';

interface PostTweetForm {
  content: string;
}

const MAX_TWEET_LENGTH = 280; // Twitter's character limit

export function PostTweet() {
  const navigate = useNavigate();
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { register, handleSubmit, watch, formState: { errors } } = useForm<PostTweetForm>();
  const content = watch('content', '');
  const remainingChars = MAX_TWEET_LENGTH - (content?.length || 0);

  const onSubmit = async (data: PostTweetForm) => {
    try {
      setIsSubmitting(true);
      await createTweet(data.content);
      // navigate('/home');
      navigate('/home?refresh=1');
    } catch (error) {
      console.error('Error posting tweet:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className={styles.container}>
      <h1>Post a Tweet</h1>
      <form onSubmit={handleSubmit(onSubmit)} className={styles.form}>
        <div className={styles.textareaContainer}>
          <textarea
            {...register('content', {
              required: 'Tweet content is required',
              maxLength: {
                value: MAX_TWEET_LENGTH,
                message: `Tweet cannot exceed ${MAX_TWEET_LENGTH} characters`
              }
            })}
            placeholder="What's happening?"
            className={styles.textarea}
          />
          <div className={styles.characterCount} style={{ color: remainingChars < 0 ? 'red' : 'inherit' }}>
            {remainingChars}
          </div>
        </div>
        {errors.content && (
          <p className={styles.error}>{errors.content.message}</p>
        )}
        <button 
          type="submit" 
          disabled={isSubmitting || remainingChars < 0}
          className={styles.submitButton}
        >
          {isSubmitting ? 'Posting...' : 'Post Tweet'}
        </button>
      </form>
    </div>
  );
} 