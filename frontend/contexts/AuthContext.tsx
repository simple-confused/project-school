'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import Cookies from 'js-cookie';
import { useRouter } from 'next/navigation';
import { User, LoginRequest } from '@/types';
import * as authApi from '@/lib/api/auth';

interface AuthContextType {
  user: User | null;
  loading: boolean;
  isLoading: boolean; // Alias for loading
  login: (credentials: LoginRequest) => Promise<void>;
  logout: () => Promise<void>;
  isAuthenticated: boolean;
  isSuperuser: boolean;
  isSchoolAdmin: boolean;
  isStaff: boolean;
  isStudent: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  // Check if user is logged in on mount
  useEffect(() => {
    const initAuth = async () => {
      const token = Cookies.get('access_token');
      
      if (token) {
        try {
          const userData = await authApi.getUserProfile();
          setUser(userData);
        } catch (error) {
          // Token invalid, clear it
          Cookies.remove('access_token');
          Cookies.remove('refresh_token');
        }
      }
      
      setLoading(false);
    };

    initAuth();
  }, []);

  const login = async (credentials: LoginRequest) => {
    try  {
      const response = await authApi.login(credentials);
      
      console.log('Login response:', response); // Debug log
      console.log('Response tokens:', response.tokens); // Debug log
      
      // Extract tokens from nested tokens object
      const accessToken = response.tokens.access;
      const refreshToken = response.tokens.refresh;
      
      console.log('Extracted tokens:', { accessToken, refreshToken }); // Debug log
      
      if (!accessToken || !refreshToken) {
        throw new Error('No tokens received from server');
      }
      
      // Save tokens to cookies
      Cookies.set('access_token', accessToken, { 
        expires: 1/24, // 1 hour
        sameSite: 'lax',
        path: '/'
      });
      Cookies.set('refresh_token', refreshToken, { 
        expires: 7, // 7 days
        sameSite: 'lax',
        path: '/'
      });

      console.log('Tokens saved to cookies'); // Debug log
      console.log('Access token:', Cookies.get('access_token')); // Debug log

      setUser(response.user);

      // Redirect based on role
      switch (response.user.role) {
        case 'superuser':
          router.push('/dashboard/superuser');
          break;
        case 'school_admin':
          router.push('/dashboard/school-admin');
          break;
        case 'staff':
          router.push('/dashboard/staff');
          break;
        case 'student':
          router.push('/dashboard/student');
          break;
        default:
          router.push('/dashboard');
      }
    } catch (error: any) {
      console.error('Login error:', error);
      throw error;
    }
  };

  const logout = async () => {
    try {
      const refreshToken = Cookies.get('refresh_token');
      
      if (refreshToken) {
        await authApi.logout(refreshToken);
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      // Clear tokens and user state
      Cookies.remove('access_token');
      Cookies.remove('refresh_token');
      setUser(null);
      router.push('/login');
    }
  };

  const value: AuthContextType = {
    user,
    loading,
    isLoading: loading, // Alias
    login,
    logout,
    isAuthenticated: !!user,
    isSuperuser: user?.role === 'superuser',
    isSchoolAdmin: user?.role === 'school_admin',
    isStaff: user?.role === 'staff',
    isStudent: user?.role === 'student',
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Custom hook to use auth context
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
