import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { PostTweet } from './PostTweet';

describe('PostTweet', () => {
  it('renders without crashing', () => {
    render(
      <MemoryRouter>
        <PostTweet />
      </MemoryRouter>
    );
  });
}); 