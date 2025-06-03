import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import { MemoryRouter } from 'react-router-dom';
import { Profile } from './Profile';

/* -- global mocks ------------------------------------------------------- */
jest.mock('../context/AuthContext', () => ({
  useAuth: () => ({ loggedIn: true }),
}));

jest.mock('../services/userAPI', () => ({
  fetchCurrentUser: jest.fn().mockResolvedValue({
    id: 'u1',
    username: 'user1',
    nickname: 'User One',
  }),
  fetchUser: jest.fn(),
}));

jest.mock('../services/tweetAPI', () => ({
  fetchTweets: jest.fn(),
}));

/* -- imports after mocks ------------------------------------------------ */
import { fetchTweets } from '../services/tweetAPI';
import { fetchCurrentUser } from '../services/userAPI';

const tweets = [
  {
    id: '1',
    content: 'Tweet 1',
    author: { id: 'u1', nickname: 'User One', username: 'user1' },
    createdAt: '2023-01-01',
  },
];

describe('Profile page', () => {
  beforeEach(() => jest.clearAllMocks());

  it('renders loading then profile with tweets', async () => {
    (fetchTweets as jest.Mock).mockResolvedValueOnce(tweets);

    render(
      <MemoryRouter>
        <Profile />
      </MemoryRouter>
    );

    expect(screen.getByText(/loading/i)).toBeInTheDocument();

    await waitFor(() => {
      /* 页面信息 */
      expect(screen.getAllByText('User One').length).toBeGreaterThan(0);
      expect(screen.getByText('@user1')).toBeInTheDocument();
      expect(screen.getByText('Tweet 1')).toBeInTheDocument();
    });

    expect(fetchCurrentUser).toHaveBeenCalled();
    expect(fetchTweets).toHaveBeenCalled();
  });

  it('renders error state when tweets fetch fails', async () => {
    (fetchTweets as jest.Mock).mockRejectedValueOnce(new Error('fail'));

    render(
      <MemoryRouter>
        <Profile />
      </MemoryRouter>
    );

    await waitFor(() => {
      expect(screen.getByText('fail')).toBeInTheDocument();
    });
  });
});
