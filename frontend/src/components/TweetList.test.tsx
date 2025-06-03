import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import { MemoryRouter } from 'react-router-dom';
import { TweetList } from './TweetList';

/* --- mock useTweets ----------------------------------------------------- */
const useTweetsMock = jest.fn();
jest.mock('../hooks/useTweets', () => ({
  useTweets: () => useTweetsMock(),
}));

const sampleTweets = [
  {
    id: '1',
    content: 'Tweet 1',
    author: { id: 'u1', nickname: 'A', username: 'a' },
    createdAt: '2023-01-01',
  },
  {
    id: '2',
    content: 'Tweet 2',
    author: { id: 'u2', nickname: 'B', username: 'b' },
    createdAt: '2023-01-02',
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

  it('shows “No tweets” message', () => {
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
});
