import { render } from '@testing-library/react';
import { createRoot } from 'react-dom/client';
import { StrictMode } from 'react';
import App from './App';
import { AuthProvider } from './context/AuthContext';

// Mock CSS imports
jest.mock('./index.css', () => ({}));

// Mock react-dom/client
jest.mock('react-dom/client', () => ({
  createRoot: jest.fn(() => ({
    render: jest.fn()
  }))
}));

// Mock App component
jest.mock('./App', () => ({
  __esModule: true,
  default: () => <div>Mocked App</div>
}));

// Mock AuthProvider
jest.mock('./context/AuthContext', () => ({
  AuthProvider: ({ children }: { children: React.ReactNode }) => <div>{children}</div>
}));

// Mock useIdleLogout
jest.mock('./hooks/useIdleLogout', () => ({
  __esModule: true,
  default: jest.fn(() => {})
}));

// Mock localStorage
const mockLocalStorage = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  clear: jest.fn()
};

Object.defineProperty(window, 'localStorage', {
  value: mockLocalStorage,
  writable: true,
  configurable: true
});

describe('Main Entry Point', () => {
  let rootDiv: HTMLDivElement;
  beforeEach(() => {
    jest.resetModules();
    jest.clearAllMocks();
    rootDiv = document.createElement('div');
    rootDiv.id = 'root';
    document.body.appendChild(rootDiv);
    document.getElementById = jest.fn((id) => (id === 'root' ? rootDiv : null));
  });
  afterEach(() => {
    document.body.removeChild(rootDiv);
  });

  it('creates root and renders app', () => {
    jest.resetModules();
    // 重新 mock 依赖
    jest.doMock('react-dom/client', () => ({
      createRoot: jest.fn(() => ({ render: jest.fn() }))
    }));
    jest.doMock('./App', () => ({
      __esModule: true,
      default: () => <div>Mocked App</div>
    }));
    jest.doMock('./context/AuthContext', () => ({
      AuthProvider: ({ children }: { children: React.ReactNode }) => <div>{children}</div>
    }));
    const { createRoot } = require('react-dom/client');
    require('./main');
    expect(createRoot).toHaveBeenCalled();
    expect(document.getElementById).toHaveBeenCalledWith('root');
  });

  it('ensures admin user exists in localStorage', () => {
    // Mock empty users
    mockLocalStorage.getItem.mockReturnValue(null);
    
    require('./main');
    
    expect(mockLocalStorage.getItem).toHaveBeenCalledWith('mockUsers');
    expect(mockLocalStorage.setItem).toHaveBeenCalled();
    
    // Verify the admin user was added
    const setItemCall = mockLocalStorage.setItem.mock.calls[0];
    expect(setItemCall[0]).toBe('mockUsers');
    const savedUsers = JSON.parse(setItemCall[1]);
    expect(savedUsers[0]).toEqual({
      id: '1',
      username: 'admin',
      nickname: 'Admin',
      password: 'admin'
    });
  });

  it('does not add admin user if it already exists', () => {
    // Mock existing users with admin
    const existingUsers = [{
      id: '1',
      username: 'admin',
      nickname: 'Admin',
      password: 'admin'
    }];
    mockLocalStorage.getItem.mockReturnValue(JSON.stringify(existingUsers));
    
    require('./main');
    
    expect(mockLocalStorage.getItem).toHaveBeenCalledWith('mockUsers');
    expect(mockLocalStorage.setItem).not.toHaveBeenCalled();
  });

  it('handles existing users without admin', () => {
    // Mock existing users without admin
    const existingUsers = [{
      id: '2',
      username: 'user',
      nickname: 'User',
      password: 'password'
    }];
    mockLocalStorage.getItem.mockReturnValue(JSON.stringify(existingUsers));
    
    require('./main');
    
    expect(mockLocalStorage.getItem).toHaveBeenCalledWith('mockUsers');
    expect(mockLocalStorage.setItem).toHaveBeenCalled();
    
    // Verify admin was added to existing users
    const setItemCall = mockLocalStorage.setItem.mock.calls[0];
    const savedUsers = JSON.parse(setItemCall[1]);
    expect(savedUsers).toHaveLength(2);
    expect(savedUsers[0]).toEqual({
      id: '1',
      username: 'admin',
      nickname: 'Admin',
      password: 'admin'
    });
  });

  it('handles invalid JSON in localStorage', () => {
    // Mock invalid JSON
    mockLocalStorage.getItem.mockReturnValue('invalid-json');
    
    require('./main');
    
    expect(mockLocalStorage.getItem).toHaveBeenCalledWith('mockUsers');
    expect(mockLocalStorage.setItem).toHaveBeenCalled();
    
    // Verify admin was added
    const setItemCall = mockLocalStorage.setItem.mock.calls[0];
    const savedUsers = JSON.parse(setItemCall[1]);
    expect(savedUsers[0]).toEqual({
      id: '1',
      username: 'admin',
      nickname: 'Admin',
      password: 'admin'
    });
  });
}); 