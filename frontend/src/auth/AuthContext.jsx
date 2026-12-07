import React, { createContext, useContext, useEffect, useMemo, useState } from 'react';
import api from '../api/client';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const expireSession = () => {
      sessionStorage.removeItem('access_token');
      setUser(null);
    };
    window.addEventListener('auth:expired', expireSession);

    const token = sessionStorage.getItem('access_token');
    if (!token) {
      setReady(true);
      return () => window.removeEventListener('auth:expired', expireSession);
    }

    let active = true;
    api.get('/api/v1/auth/me')
      .then(({ data }) => {
        if (active) setUser(data);
      })
      .catch(() => {
        sessionStorage.removeItem('access_token');
      })
      .finally(() => {
        if (active) setReady(true);
      });

    return () => {
      active = false;
      window.removeEventListener('auth:expired', expireSession);
    };
  }, []);

  const value = useMemo(() => ({
    user,
    ready,
    async login(email, password) {
      const { data } = await api.post('/api/v1/auth/login', { email, password });
      sessionStorage.setItem('access_token', data.access_token);
      setUser(data.user);
    },
    async logout() {
      let logoutError;
      try {
        if (sessionStorage.getItem('access_token')) {
          await api.post('/api/v1/auth/logout');
        }
      } catch (error) {
        logoutError = error;
      } finally {
        sessionStorage.removeItem('access_token');
        setUser(null);
      }
      if (logoutError) throw logoutError;
    },
  }), [user, ready]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
}
