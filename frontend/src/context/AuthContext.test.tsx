import React from 'react';
import { render, screen, act, fireEvent } from '@testing-library/react';
import '@testing-library/jest-dom';
import { AuthProvider, useAuth } from './AuthContext';
import { MemoryRouter } from 'react-router-dom';

// Mock useIdleLogout (named export)
jest.mock('../hooks/useIdleLogout', () => ({
  __esModule: true,
  useIdleLogout: jest.fn(() => {})
}));

describe('AuthContext', () => {
  const TestComponent = () => {
    const { loggedIn, login, logout } = useAuth();
    return (
      <div>
        <div data-testid="login-status">{loggedIn ? 'logged-in' : 'logged-out'}</div>
        <button onClick={() => login('test')}>Login</button>
        <button onClick={logout}>Logout</button>
      </div>
    );
  };

  beforeEach(() => {
    localStorage.clear();
    jest.clearAllMocks();
  });

  it('provides authentication context', () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <TestComponent />
        </AuthProvider>
      </MemoryRouter>
    );

    expect(screen.getByTestId('login-status')).toHaveTextContent('logged-out');
  });

  it('handles login', () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <TestComponent />
        </AuthProvider>
      </MemoryRouter>
    );

    fireEvent.click(screen.getByText('Login'));
    expect(screen.getByTestId('login-status')).toHaveTextContent('logged-in');
  });

  it('handles logout', () => {
    render(
      <MemoryRouter>
        <AuthProvider>
          <TestComponent />
        </AuthProvider>
      </MemoryRouter>
    );

    // First login
    fireEvent.click(screen.getByText('Login'));
    expect(screen.getByTestId('login-status')).toHaveTextContent('logged-in');

    // Then logout
    fireEvent.click(screen.getByText('Logout'));
    expect(screen.getByTestId('login-status')).toHaveTextContent('logged-out');
  });
}); 