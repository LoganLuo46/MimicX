// src/main.tsx
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import './index.css';
import App from './App';
import { AuthProvider } from './context/AuthContext';
import type { User } from './services/userAPI';
import IdleLogoutWatcher from './components/IdleLogoutWatcher';

function ensureAdminUserExists() {
  const usersRaw = localStorage.getItem('mockUsers');
  let users: User[] = [];
  try {
    users = usersRaw ? JSON.parse(usersRaw) as User[] : [];
  } catch {
    users = [];
  }
  const adminExists = users.some(u => u.id === '1');

  if (!adminExists) {
    const admin: User = {
      id: '1',
      username: 'admin',
      nickname: 'Admin',
      password: 'admin'
    };
    users.unshift(admin);
    localStorage.setItem('mockUsers', JSON.stringify(users));
  }
}

ensureAdminUserExists();

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <AuthProvider>
      <App />
      <IdleLogoutWatcher />
    </AuthProvider>
  </StrictMode>
);
