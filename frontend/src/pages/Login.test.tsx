import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import { Login } from './Login';
import { useAuth } from '../context/AuthContext';
import { login as mockLogin } from '../services/userAPI';
import { BrowserRouter } from 'react-router-dom';

// Mock userAPI.login
jest.mock('../services/userAPI', () => ({
  login: jest.fn(),
}));

// Mock useAuth
const loginMock = jest.fn();
jest.mock('../context/AuthContext', () => ({
  useAuth: () => ({ login: loginMock }),
}));

// Mock useNavigate
const navigateMock = jest.fn();
jest.mock('react-router-dom', () => {
  const actual = jest.requireActual('react-router-dom');
  return {
    ...actual,
    useNavigate: () => navigateMock,
  };
});

describe('Login Page', () => {
  afterEach(() => {
    jest.clearAllMocks();
  });

  function setup() {
    render(
      <BrowserRouter>
        <Login />
      </BrowserRouter>
    );
  }

  it('renders username, password inputs and Login button', () => {
    setup();
    expect(screen.getByLabelText(/username/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/password/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /login/i })).toBeInTheDocument();
  });

  it('shows required errors when submitting empty form', async () => {
    setup();
    fireEvent.click(screen.getByRole('button', { name: /login/i }));
    expect(await screen.findByText(/username is required/i)).toBeInTheDocument();
    expect(await screen.findByText(/password is required/i)).toBeInTheDocument();
  });

  it('shows error when backend login fails', async () => {
    (mockLogin as jest.Mock).mockRejectedValueOnce(new Error('Invalid username or password'));
    setup();
    fireEvent.change(screen.getByLabelText(/username/i), { target: { value: 'user' } });
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'wrong' } });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));
    expect(await screen.findByText(/invalid username or password/i)).toBeInTheDocument();
    expect(loginMock).not.toHaveBeenCalled();
    expect(navigateMock).not.toHaveBeenCalled();
  });

  it('calls AuthContext.login and navigates on successful login', async () => {
    (mockLogin as jest.Mock).mockResolvedValueOnce({ token: 'mock' });
    setup();
    fireEvent.change(screen.getByLabelText(/username/i), { target: { value: 'user' } });
    fireEvent.change(screen.getByLabelText(/password/i), { target: { value: 'pass' } });
    fireEvent.click(screen.getByRole('button', { name: /login/i }));
    await waitFor(() => {
      expect(loginMock).toHaveBeenCalledWith('mock');
      expect(navigateMock).toHaveBeenCalledWith('/home');
    });
    expect(screen.queryByText(/invalid username or password/i)).not.toBeInTheDocument();
  });
}); 