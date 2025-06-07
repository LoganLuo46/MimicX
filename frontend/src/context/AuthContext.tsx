import React, { createContext, useContext, useState, type ReactNode } from 'react';

interface AuthContextType {
  loggedIn: boolean;
  token: string | null;
  login: (token: string) => void;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => {
    return sessionStorage.getItem('token');
  });
  const [loggedIn, setLoggedIn] = useState(() => {
    return !!sessionStorage.getItem('token');
  });

  const login = (newToken: string) => {
    sessionStorage.setItem('token', newToken);
    setToken(newToken);
    setLoggedIn(true);
  };

  const logout = () => {
    sessionStorage.removeItem('token');
    setToken(null);
    setLoggedIn(false);
  };

  const value: AuthContextType = { loggedIn, token, login, logout };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
