import apiClient from './client';
import { Staff, PaginatedResponse, CreateUserRequest, MessageResponse } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All Staff
export const listStaff = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  employment_status?: 'active' | 'resigned';
  designation?: string;
  ordering?: string;
  school?: number;
}): Promise<PaginatedResponse<Staff>> => {
  const response = await apiClient.get<PaginatedResponse<Staff>>(`${BASE_URL}/staff/`, { params });
  return response.data;
};

// Create Staff
export const createStaff = async (data: any): Promise<Staff> => {
  if (data && data.profile_picture instanceof File) {
    const formData = new FormData();
    Object.keys(data).forEach((key) => {
      const value = (data as any)[key];
      if (value === null || value === undefined) return;
      if (value instanceof File) {
        formData.append(key, value);
      } else {
        formData.append(key, String(value));
      }
    });

    const response = await apiClient.post<Staff>(`${BASE_URL}/staff/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  }

  const response = await apiClient.post<Staff>(`${BASE_URL}/staff/`, data);
  return response.data;
};

// Get Staff Details
export const getStaff = async (id: number): Promise<Staff> => {
  const response = await apiClient.get<{ staff: Staff }>(`${BASE_URL}/staff/${id}/`);
  return response.data.staff;
};

// Update Staff (Full)
export const updateStaff = async (id: number, data: any): Promise<Staff> => {
  if (data && data.profile_picture instanceof File) {
    const formData = new FormData();
    Object.keys(data).forEach((key) => {
      const value = (data as any)[key];
      if (value === null || value === undefined) return;
      if (value instanceof File) {
        formData.append(key, value);
      } else {
        formData.append(key, String(value));
      }
    });

    const response = await apiClient.put<Staff>(`${BASE_URL}/staff/${id}/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  }

  const response = await apiClient.put<Staff>(`${BASE_URL}/staff/${id}/`, data);
  return response.data;
};

// Update Staff (Partial)
export const patchStaff = async (id: number, data: Partial<{
  name: string;
  designation: string;
  qualifications: string;
  mobile: string;
  joining_date: string;
  employment_status: 'active' | 'resigned';
  monthly_salary: string;
  bank_account_no: string;
  bank_name: string;
  ifsc_code: string;
}>): Promise<Staff> => {
  const response = await apiClient.patch<Staff>(`${BASE_URL}/staff/${id}/`, data);
  return response.data;
};

// Delete Staff
export const deleteStaff = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/staff/${id}/`);
};

// List Active Staff
export const listActiveStaff = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<Staff>> => {
  const response = await apiClient.get<PaginatedResponse<Staff>>(`${BASE_URL}/staff/active/`, { params });
  return response.data;
};

// List Resigned Staff
export const listResignedStaff = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<Staff>> => {
  const response = await apiClient.get<PaginatedResponse<Staff>>(`${BASE_URL}/staff/resigned/`, { params });
  return response.data;
};

// Create User Account for Staff
export const createStaffUser = async (
  id: number,
  data: CreateUserRequest
): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/staff/${id}/create_user/`,
    data
  );
  return response.data;
};
