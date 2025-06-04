import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import { MemoryRouter } from 'react-router-dom';
import { TweetList } from './TweetList';

/* --- mock useTweets ----------------------------------------------------- */
const useTweetsMock = jest.fn();
jest.mock('../hooks/useTweets', () => ({
  useTweets: () => ({
    data: sampleTweets,
    isLoading: false,
    error: null,
    refetch: jest.fn()
  })
}));

const sampleTweets = [
  {
    id: '1',
    user_id: 'u1',
    content: 'Tweet 1',
    timestamp: '2023-01-01T00:00:00Z',
    like_count: 0,
    liked_by_me: false,
    retweet_count: 0,
    retweeted_by_me: false,
  },
  {
    id: '2',
    user_id: 'u2',
    content: 'Tweet 2',
    timestamp: '2023-01-02T00:00:00Z',
    like_count: 0,
    liked_by_me: false,
    retweet_count: 0,
    retweeted_by_me: false,
  },
];

describe('TweetList', () => {
  it('shows spinner while loading', () => {
    useTweetsMock.mockReturnValue({
      data: null,
      isLoading: true,
      error: null,
      refetch: jest.fn(),
    });

    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );
    expect(screen.getByLabelText(/loading/i)).toBeInTheDocument();
  });

  it('shows ErrorFallback and retries', async () => {
    const refetch = jest.fn();
    useTweetsMock.mockReturnValue({
      data: null,
      isLoading: false,
      error: new Error('boom'),
      refetch,
    });

    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );

    expect(screen.getByText(/something went wrong/i)).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /try again/i }));
    expect(refetch).toHaveBeenCalled();
  });

  it('shows "No tweets" message', () => {
    useTweetsMock.mockReturnValue({
      data: [],
      isLoading: false,
      error: null,
      refetch: jest.fn(),
    });

    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );
    expect(screen.getByText(/no tweets to display/i)).toBeInTheDocument();
  });

  it('renders list of TweetCard components', () => {
    useTweetsMock.mockReturnValue({
      data: sampleTweets,
      isLoading: false,
      error: null,
      refetch: jest.fn(),
    });

    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );
    expect(screen.getByText('Tweet 1')).toBeInTheDocument();
    expect(screen.getByText('Tweet 2')).toBeInTheDocument();
  });

  it('renders tweets', () => {
    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );
    expect(screen.getByText('Hello World')).toBeInTheDocument();
    expect(screen.getByText('Another Tweet')).toBeInTheDocument();
  });

  it('renders empty state when no tweets', () => {
    jest.spyOn(require('../hooks/useTweets'), 'useTweets').mockReturnValue({
      data: [],
      isLoading: false,
      error: null,
      refetch: jest.fn()
    });
    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );
    expect(screen.getByText('No tweets to display')).toBeInTheDocument();
  });

  it('renders loading state', () => {
    jest.spyOn(require('../hooks/useTweets'), 'useTweets').mockReturnValue({
      data: [],
      isLoading: true,
      error: null,
      refetch: jest.fn()
    });
    render(
      <MemoryRouter>
        <TweetList />
      </MemoryRouter>
    );
    expect(screen.getByText('Loading...')).toBeInTheDocument();
  });
});
