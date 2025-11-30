import apiClient from './client';
import axios from 'axios';
import {
  LoginRequest,
  LoginResponse,
  RegisterSchoolRequest,
  User,
} from '@/types';

const AUTH_BASE_URL = process.env.NEXT_PUBLIC_API_URL?.replace('/school', '') || 'http://127.0.0.1:8000/api/v1';

// Login
export const login = async (credentials: LoginRequest): Promise<LoginResponse> => {
  const response = await axios.post<LoginResponse>(
    `${AUTH_BASE_URL}/school/auth/login/`,
    credentials
  );
  return response.data;
};

// Register School
export const registerSchool = async (data: RegisterSchoolRequest | FormData): Promise<any> => {
  const response = await axios.post(
    `${AUTH_BASE_URL}/school/auth/register-school/`,
    data,
    {
      headers: data instanceof FormData ? {
        'Content-Type': 'multipart/form-data',
      } : {},
    }
  );
  return response.data;
};

// Get User Profile
export const getUserProfile = async (): Promise<User> => {
  const response = await apiClient.get<User>('/auth/profile/');
  return response.data;
};

// Refresh Token
export const refreshToken = async (refresh: string): Promise<{ access: string }> => {
  const response = await axios.post<{ access: string }>(
    `${AUTH_BASE_URL}/school/auth/token/refresh/`,
    { refresh }
  );
  return response.data;
};

// Logout
export const logout = async (refresh: string): Promise<void> => {
  await apiClient.post('/auth/logout/', { refresh });
};
