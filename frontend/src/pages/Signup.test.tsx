import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { Signup } from './Signup';

describe('Signup', () => {
  it('renders without crashing', () => {
    render(
      <MemoryRouter>
        <Signup />
      </MemoryRouter>
    );
  });
}); 