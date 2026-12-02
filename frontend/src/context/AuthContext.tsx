import React, { createContext, useContext, useEffect, useState, useCallback } from "react";
import { api, clearStoredTokens, getStoredTokens, setStoredTokens } from "../services/api";
import type { AgeGroup, TokenResponse, User, UserRole } from "../types";

interface RegisterPayload {
  email: string;
  password: string;
  full_name: string;
  role: Exclude<UserRole, "admin">;
  age_group?: AgeGroup;
  display_alias?: string;
  school_code?: string;
  accessibility_mode?: boolean;
  privacy_accepted: boolean;
}

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  accessibleMode: boolean;
  toggleAccessibleMode: () => Promise<void>;
  login: (email: string, password: string) => Promise<User>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => Promise<void>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);
const ACCESSIBLE_KEY = "kidshield_accessible_mode";

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [accessibleMode, setAccessibleMode] = useState<boolean>(() => {
    return localStorage.getItem(ACCESSIBLE_KEY) === "true";
  });

  useEffect(() => {
    document.documentElement.classList.toggle("accessible-mode", accessibleMode);
    localStorage.setItem(ACCESSIBLE_KEY, String(accessibleMode));
  }, [accessibleMode]);

  const refreshProfile = useCallback(async () => {
    const { accessToken } = getStoredTokens();
    if (!accessToken) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const res = await api.get<User>("/auth/me");
      setUser(res.data);
      if (typeof res.data.accessibility_mode === "boolean") {
        setAccessibleMode(res.data.accessibility_mode);
      }
    } catch {
      clearStoredTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshProfile();
  }, [refreshProfile]);

  const login = async (email: string, password: string): Promise<User> => {
    const res = await api.post<TokenResponse>("/auth/login", { email, password });
    setStoredTokens(res.data.access_token, res.data.refresh_token);
    setUser(res.data.user);
    if (typeof res.data.user.accessibility_mode === "boolean") {
      setAccessibleMode(res.data.user.accessibility_mode);
    }
    return res.data.user;
  };

  const register = async (payload: RegisterPayload): Promise<User> => {
    const res = await api.post<TokenResponse>("/auth/register", payload);
    setStoredTokens(res.data.access_token, res.data.refresh_token);
    setUser(res.data.user);
    if (typeof res.data.user.accessibility_mode === "boolean") {
      setAccessibleMode(res.data.user.accessibility_mode);
    }
    return res.data.user;
  };

  const toggleAccessibleMode = async () => {
    const next = !accessibleMode;
    setAccessibleMode(next);
    if (user) {
      try {
        const res = await api.patch<User>("/auth/me", { accessibility_mode: next });
        setUser(res.data);
      } catch {
        // Keep local toggle active even if network fails
      }
    }
  };

  const logout = async () => {
    const { refreshToken } = getStoredTokens();
    try {
      if (refreshToken) {
        await api.post("/auth/logout", { refresh_token: refreshToken });
      }
    } catch {
      // Ignore network errors on logout and always clear local session
    } finally {
      clearStoredTokens();
      setUser(null);
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        accessibleMode,
        toggleAccessibleMode,
        login,
        register,
        logout,
        refreshProfile,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}
