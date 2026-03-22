import { createContext, useContext, useState, type ReactNode } from 'react';
import type { LoginResponse } from '../types';

interface AuthContextValue {
  user: LoginResponse | null;
  login: (user: LoginResponse) => void;
  logout: () => void;
  isLoggedIn: boolean;
  isManager: boolean;
  updateUser: (user: LoginResponse) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

const STORAGE_KEY = 'auth_user';

function loadUser(): LoginResponse | null {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<LoginResponse | null>(loadUser);

  const login = (userData: LoginResponse) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(userData));
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem(STORAGE_KEY);
    setUser(null);
  };

  const updateUser = (userData: LoginResponse) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(userData));
    setUser(userData);
  };
  return (
    <AuthContext.Provider value={{
      user,
      login,
      logout,
      updateUser,
      isLoggedIn: user !== null,
      isManager: user?.role === 'MANAGER',
    }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>');
  return ctx;
}
