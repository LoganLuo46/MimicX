import React from 'react';
import { render } from '@testing-library/react';
import { MemoryRouter, Routes, Route } from 'react-router-dom';
import AppLayout from './AppLayout';
import { AuthProvider } from '../context/AuthContext';

// mock useIdleLogout
jest.mock('../hooks/useIdleLogout', () => ({
  useIdleLogout: () => {},
}));

describe('AppLayout', () => {
  it('renders children', () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <Routes>
            <Route path="/" element={<AppLayout />}>
              <Route index element={<div>child</div>} />
            </Route>
          </Routes>
        </AuthProvider>
      </MemoryRouter>
    );
  });
}); 