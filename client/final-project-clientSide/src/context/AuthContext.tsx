import { createContext, useContext, useEffect, useState } from "react";

import type { RegisterPayload, User } from "../types/auth/types";
import { fakeLogin, fakeRegister } from "../services/authService";

type AuthContextType = {
  user: User | null;
  login: (payload: { phone: string; password: string }) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => void;
  isAuthenticated: boolean;
};
const AuthContext = createContext<AuthContextType | null>(null);

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const stored = localStorage.getItem("user");
    if (stored) setUser(JSON.parse(stored));
  }, []);

const login = async (payload: { phone: string; password: string }) => {
  try {
    const user = await fakeLogin(payload.phone, payload.password);
    localStorage.setItem("user", JSON.stringify(user));
    setUser(user);
  } catch (err) {
    console.error(err);
    throw err;
  }
};

const register = async (payload: RegisterPayload): Promise<User> => {
  const user = await fakeRegister(payload);

  localStorage.setItem("user", JSON.stringify(user));
  setUser(user);

  return user; 
};;

  const logout = () => {
    localStorage.removeItem("user");
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        login,
        register,
        logout,
        isAuthenticated: !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
};
