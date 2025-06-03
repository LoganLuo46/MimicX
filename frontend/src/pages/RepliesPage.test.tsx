import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { RepliesPage } from './RepliesPage';

describe('RepliesPage', () => {
  it('renders without crashing', () => {
    render(
      <MemoryRouter initialEntries={['/replies/123']}>
        <Routes>
          <Route path="/replies/:tweetId" element={<RepliesPage />} />
        </Routes>
      </MemoryRouter>
    );
  });
}); 