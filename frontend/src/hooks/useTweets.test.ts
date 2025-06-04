import { renderHook, act } from '@testing-library/react';
import { useTweets } from './useTweets';

jest.mock('../services/tweetAPI', () => ({
  fetchTweetFeed: jest.fn(() => Promise.resolve([])),
  postTweet: jest.fn(() => Promise.resolve({})),
}));

describe('useTweets', () => {
  it('should be defined', () => {
    const { result } = renderHook(() => useTweets());
    expect(result.current).toBeDefined();
  });
}); 