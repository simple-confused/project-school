import apiClient from './client';
import { School, PaginatedResponse, MessageResponse, StartSubscriptionRequest } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All Schools (with pagination & filters)
export const listSchools = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  active?: boolean;
  ordering?: string;
}): Promise<PaginatedResponse<School>> => {
  const response = await apiClient.get<PaginatedResponse<School>>(`${BASE_URL}/schools/`, { params });
  return response.data;
};

// Create School
export const createSchool = async (data: FormData | {
  name: string;
  mobile: string;
  email?: string;
  address?: string;
  logo?: File;
}): Promise<School> => {
  const formData = data instanceof FormData ? data : createFormData(data);
  const response = await apiClient.post<School>(`${BASE_URL}/schools/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Get School Details
export const getSchool = async (id: number): Promise<School> => {
  const response = await apiClient.get<School>(`${BASE_URL}/schools/${id}/`);
  return response.data;
};

// Update School (Full)
export const updateSchool = async (id: number, data: FormData | {
  name: string;
  mobile: string;
  email?: string;
  address?: string;
  logo?: File;
}): Promise<School> => {
  const formData = data instanceof FormData ? data : createFormData(data);
  const response = await apiClient.put<School>(`${BASE_URL}/schools/${id}/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Update School (Partial)
export const patchSchool = async (id: number, data: FormData | Partial<{
  name: string;
  mobile: string;
  email: string;
  address: string;
  logo: File;
  payment_amount: string;
  last_payment_date: string;
}>): Promise<School> => {
  const formData = data instanceof FormData ? data : createFormData(data);
  const response = await apiClient.patch<School>(`${BASE_URL}/schools/${id}/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

// Helper function to create FormData from object
const createFormData = (data: any): FormData => {
  const formData = new FormData();
  Object.keys(data).forEach(key => {
    if (data[key] !== undefined && data[key] !== null) {
      if (data[key] instanceof File) {
        formData.append(key, data[key]);
      } else {
        formData.append(key, String(data[key]));
      }
    }
  });
  return formData;
};

// Delete School
export const deleteSchool = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/schools/${id}/`);
};

// Start/Renew Subscription
export const startSubscription = async (
  id: number,
  data: StartSubscriptionRequest
): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/schools/${id}/start_subscription/`,
    data
  );
  return response.data;
};

// End Subscription
export const endSubscription = async (id: number): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(`${BASE_URL}/schools/${id}/end_subscription/`);
  return response.data;
};

// List Inactive Schools
export const listInactiveSchools = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<School>> => {
  const response = await apiClient.get<PaginatedResponse<School>>(`${BASE_URL}/schools/inactive/`, { params });
  return response.data;
};

// List Schools Expiring Soon (within 7 days)
export const listExpiringSoonSchools = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<School>> => {
  const response = await apiClient.get<PaginatedResponse<School>>(`${BASE_URL}/schools/expiring_soon/`, { params });
  return response.data;
};

// List Expired Schools
export const listExpiredSchools = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<School>> => {
  const response = await apiClient.get<PaginatedResponse<School>>(`${BASE_URL}/schools/expired/`, { params });
  return response.data;
};
