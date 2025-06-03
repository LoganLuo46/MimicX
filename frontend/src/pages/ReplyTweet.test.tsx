import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { ReplyTweet } from './ReplyTweet';

describe('ReplyTweet', () => {
  it('renders without crashing', () => {
    render(
      <MemoryRouter initialEntries={['/reply/123']}>
        <Routes>
          <Route path="/reply/:tweetId" element={<ReplyTweet />} />
        </Routes>
      </MemoryRouter>
    );
  });
}); 