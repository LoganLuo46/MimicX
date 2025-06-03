import { renderHook } from '@testing-library/react';
import { useIdleLogout } from './useIdleLogout';
import { act } from 'react';

// Mock useAuth
jest.mock('../context/AuthContext', () => ({
  useAuth: () => ({ logout: jest.fn() }),
}));

describe('useIdleLogout', () => {
  beforeEach(() => {
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('calls logout after timeout', () => {
    const logout = jest.fn();
    renderHook(() => useIdleLogout(logout));

    act(() => {
      jest.advanceTimersByTime(30 * 60 * 1000); // 30 minutes
    });

    expect(logout).toHaveBeenCalled();
  });

  it('resets timer on user activity', () => {
    const logout = jest.fn();
    renderHook(() => useIdleLogout(logout));

    // Simulate user activity
    act(() => {
      document.dispatchEvent(new MouseEvent('mousemove'));
      jest.advanceTimersByTime(15 * 60 * 1000); // 15 minutes
    });

    expect(logout).not.toHaveBeenCalled();

    // Simulate more user activity
    act(() => {
      document.dispatchEvent(new MouseEvent('mousemove'));
      jest.advanceTimersByTime(15 * 60 * 1000); // 15 more minutes
    });

    expect(logout).not.toHaveBeenCalled();

    // Wait for full timeout
    act(() => {
      jest.advanceTimersByTime(30 * 60 * 1000); // 30 minutes
    });

    expect(logout).toHaveBeenCalled();
  });

  it('does not start timer when condition is false', () => {
    const logout = jest.fn();
    renderHook(() => useIdleLogout(logout, false));

    act(() => {
      jest.advanceTimersByTime(30 * 60 * 1000); // 30 minutes
    });

    expect(logout).not.toHaveBeenCalled();
  });
});
