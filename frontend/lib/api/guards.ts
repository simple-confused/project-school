import apiClient from './client';
import { Guard } from '@/types';

export const listGuards = async (params: any = {}) => {
  const res = await apiClient.get('/guards/', { params });
  return res.data;
};

export const createGuard = async (data: any): Promise<Guard> => {
  // handle file upload
  if (data && data.profile_picture instanceof File) {
    const formData = new FormData();
    Object.keys(data).forEach((key) => {
      const value = (data as any)[key];
      if (value === null || value === undefined) return;
      if (value instanceof File) formData.append(key, value);
      else formData.append(key, String(value));
    });

    const res = await apiClient.post('/guards/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  }

  const res = await apiClient.post('/guards/', data);
  return res.data;
};

export const updateGuard = async (id: number, data: any): Promise<Guard> => {
  if (data && data.profile_picture instanceof File) {
    const formData = new FormData();
    Object.keys(data).forEach((key) => {
      const value = (data as any)[key];
      if (value === null || value === undefined) return;
      if (value instanceof File) formData.append(key, value);
      else formData.append(key, String(value));
    });

    const res = await apiClient.put(`/guards/${id}/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return res.data;
  }

  const res = await apiClient.patch(`/guards/${id}/`, data);
  return res.data;
};

export const deleteGuard = async (id: number) => {
  await apiClient.delete(`/guards/${id}/`);
};

export const getGuard = async (id: number) => {
  const res = await apiClient.get(`/guards/${id}/`);
  return res.data;
};

export default { listGuards, createGuard, updateGuard, deleteGuard, getGuard };
