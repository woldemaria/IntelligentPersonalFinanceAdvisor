import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from 'react';

import authService from '../services/authService';
import { getAccessToken } from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isInitializing, setIsInitializing] = useState(true);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    let mounted = true;

    const initializeAuth = async () => {
      try {
        if (!getAccessToken()) {
          localStorage.removeItem('ifa_user');
          return;
        }

        const currentUser = await authService.getCurrentUser();

        if (mounted) {
          setUser(currentUser);
          localStorage.setItem('ifa_user', JSON.stringify(currentUser));
        }
      } catch {
        authService.logout();

        if (mounted) {
          setUser(null);
        }
      } finally {
        if (mounted) {
          setIsInitializing(false);
        }
      }
    };

    initializeAuth();

    return () => {
      mounted = false;
    };
  }, []);

  const login = useCallback(async (email, password) => {
    setIsLoading(true);

    try {
      const result = await authService.login(email, password);

      setUser(result.user);
      localStorage.setItem('ifa_user', JSON.stringify(result.user));

      return result.user;
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback(async (userData) => {
    setIsLoading(true);

    try {
      return await authService.register(userData);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const logout = useCallback(() => {
    authService.logout();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({
      user,
      isAuthenticated: Boolean(user && getAccessToken()),
      isInitializing,
      isLoading,
      login,
      register,
      logout,
    }),
    [user, isInitializing, isLoading, login, register, logout]
  );

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuthContext() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error('useAuthContext must be used within an AuthProvider.');
  }

  return context;
}

export default AuthContext;
