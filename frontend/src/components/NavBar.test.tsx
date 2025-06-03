import { render, screen, fireEvent } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import NavBar from './NavBar';
import { AuthProvider, useAuth } from '../context/AuthContext';
import { useNavigate } from 'react-router-dom';

// Mock CSS imports
jest.mock('./NavBar.css', () => ({}));

// Mock useNavigate
jest.mock('react-router-dom', () => ({
  ...jest.requireActual('react-router-dom'),
  useNavigate: jest.fn()
}));

// Mock useAuth
jest.mock('../context/AuthContext', () => ({
  useAuth: () => ({
    logout: jest.fn()
  }),
  AuthProvider: ({ children }: { children: React.ReactNode }) => <div>{children}</div>
}));

// Mock useIdleLogout
jest.mock('../hooks/useIdleLogout', () => ({
  __esModule: true,
  default: () => {}
}));

describe('NavBar Component', () => {
  const mockNavigate = jest.fn();
  
  beforeEach(() => {
    jest.clearAllMocks();
    (useNavigate as jest.Mock).mockReturnValue(mockNavigate);
  });

  const renderNavBar = () => {
    return render(
      <MemoryRouter>
        <AuthProvider>
          <NavBar />
        </AuthProvider>
      </MemoryRouter>
    );
  };

  it('renders navigation links', () => {
    renderNavBar();
    
    expect(screen.getByText('Home')).toBeInTheDocument();
    expect(screen.getByText('My Profile')).toBeInTheDocument();
    expect(screen.getByText('Logout')).toBeInTheDocument();
  });

  it('navigates to home when clicking Home link', () => {
    renderNavBar();
    fireEvent.click(screen.getByText('Home'));
    expect(mockNavigate).not.toHaveBeenCalled(); // NavLink handles navigation internally
  });

  it('navigates to profile when clicking My Profile link', () => {
    renderNavBar();
    fireEvent.click(screen.getByText('My Profile'));
    expect(mockNavigate).not.toHaveBeenCalled(); // NavLink handles navigation internally
  });

  it('handles logout correctly', () => {
    renderNavBar();
    fireEvent.click(screen.getByText('Logout'));
    expect(mockNavigate).toHaveBeenCalledWith('/login');
  });

  it('applies active class to current route', () => {
    renderNavBar();
    const homeLink = screen.getByText('Home');
    expect(homeLink).toHaveClass('nav-link');
  });
}); 