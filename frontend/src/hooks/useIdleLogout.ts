import { useEffect, useRef } from 'react';
import { useAuth } from '../context/AuthContext';

// Use a default value if import.meta is not available (for testing)
const IDLE_TIMEOUT_MS = 30 * 60 * 1000; // Default to 30 minutes

export function useIdleLogout(logoutFn?: () => void, condition: boolean = true) {
  const { logout: authLogout } = useAuth();
  const timeoutRef = useRef<number | undefined>(undefined);

  useEffect(() => {
    if (!condition) return;

    const resetTimer = () => {
      if (timeoutRef.current) {
        window.clearTimeout(timeoutRef.current);
      }
      timeoutRef.current = window.setTimeout(() => {
        if (logoutFn) {
          logoutFn();
        } else {
          authLogout();
        }
      }, IDLE_TIMEOUT_MS);
    };

    // Events to track
    const events = ['mousedown', 'mousemove', 'keypress', 'scroll', 'touchstart'];

    // Set initial timer
    resetTimer();

    // Add event listeners
    events.forEach(event => {
      document.addEventListener(event, resetTimer);
    });

    // Cleanup
    return () => {
      if (timeoutRef.current) {
        window.clearTimeout(timeoutRef.current);
      }
      events.forEach(event => {
        document.removeEventListener(event, resetTimer);
      });
    };
  }, [logoutFn, authLogout, condition]);
} 