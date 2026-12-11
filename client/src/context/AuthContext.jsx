import { useEffect, useState } from 'react';
import { AuthContext } from './auth-context';
import { api } from '../services/api';

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.get('/auth/me')
      .then(({ user: currentUser }) => setUser(currentUser))
      .catch(() => setUser(null))
      .finally(() => setIsLoading(false));
  }, []);

  const login = async (credentials) => {
    const { user: signedInUser } = await api.post('/auth/login', credentials);
    setUser(signedInUser);
  };

  const register = async (account) => {
    const { user: newUser } = await api.post('/auth/register', account);
    setUser(newUser);
  };

  const updateProfile = async (profile) => {
    const { user: updatedUser } = await api.patch('/auth/me', profile);
    setUser(updatedUser);
  };

  const logout = async () => {
    try { await api.post('/auth/logout', {}); } catch { /* Local logout still clears app state. */ }
    setUser(null);
  };

  return <AuthContext.Provider value={{ user, isLoading, login, register, updateProfile, logout }}>{children}</AuthContext.Provider>;
};
