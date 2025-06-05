import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import { MemoryRouter } from 'react-router-dom';
import { TweetCard } from './TweetCard';

/* -- mock navigate ------------------------------------------------------ */
const navigateMock = jest.fn();
jest.mock('react-router-dom', () => {
  const actual = jest.requireActual('react-router-dom');
  return { ...actual, useNavigate: () => navigateMock };
});

/* -- fixture ------------------------------------------------------------ */
const tweet = {
  id: '1',
  user_id: 'u1',
  content: 'Hello\nWorld',
  created_at: '2023-01-01T00:00:00Z',
  like_count: 0,
  liked_by_me: false,
  retweet_count: 0,
  retweeted_by_me: false,
  user_nickname: 'Test User',
  username: 'testuser',
};

describe('TweetCard', () => {
  afterEach(() => jest.clearAllMocks());

  it('renders author and multi-line content', () => {
    render(
      <MemoryRouter>
        <TweetCard tweet={tweet} />
      </MemoryRouter>
    );

    // 多行文本整体匹配
    expect(screen.getByText(/Hello\s*World/)).toBeInTheDocument();
    expect(screen.getByText(tweet.user_nickname)).toBeInTheDocument();
  });

  it('fires onAuthorClick when nickname clicked', () => {
    const onAuthorClick = jest.fn();
    render(
      <MemoryRouter>
        <TweetCard tweet={tweet} onAuthorClick={onAuthorClick} />
      </MemoryRouter>
    );
    fireEvent.click(screen.getByText(tweet.user_nickname));
    expect(onAuthorClick).toHaveBeenCalledTimes(1);
  });

  it('contains a <time> element for timestamp', () => {
    const { container } = render(
      <MemoryRouter>
        <TweetCard tweet={tweet} />
      </MemoryRouter>
    );
    expect(container.querySelector('time')).not.toBeNull();
  });

  it('navigates via action buttons', () => {
    render(
      <MemoryRouter>
        <TweetCard tweet={tweet} />
      </MemoryRouter>
    );
    fireEvent.click(screen.getByText(/reply/i));
    expect(navigateMock).toHaveBeenCalledWith('/reply/1');

    fireEvent.click(screen.getByText(/view replies/i));
    expect(navigateMock).toHaveBeenCalledWith('/tweet/1/replies');
  });
});
