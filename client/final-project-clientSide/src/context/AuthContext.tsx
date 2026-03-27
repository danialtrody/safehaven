import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { useNavigate } from "react-router-dom";
import type { LoginResponse } from "../types";
import { setUnauthorizedCallback } from "../api/authCallback";

interface AuthContextValue {
  user: LoginResponse | null;
  login: (user: LoginResponse) => void;
  logout: () => void;
  isLoggedIn: boolean;
  isManager: boolean;
  updateUser: (patch: Partial<LoginResponse>) => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

const STORAGE_KEY = "auth_user";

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
  const navigate = useNavigate();

  useEffect(() => {
    if (user) {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(user));
    } else {
      localStorage.removeItem(STORAGE_KEY);
    }
  }, [user]);

  useEffect(() => {
    setUnauthorizedCallback(() => {
      setUser(null);
      navigate("/login");
    });
  }, [navigate]);

  const login = (userData: LoginResponse) => {
    setUser(userData);
  };

  const logout = () => {
    setUser(null);
  };

  const updateUser = (patch: Partial<LoginResponse>) => {
    setUser((prev) => {
      if (!prev) return null;
      // Shallow merge: PATCH bodies usually omit unchanged keys — spread keeps the rest of the session
      return { ...prev, ...patch };
    });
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
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
