import apiClient from './client';
import { Student, PaginatedResponse, CreateUserRequest, MessageResponse } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All Students
export const listStudents = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  classroom?: number;
  enrollment_status?: 'active' | 'inactive';
  gender?: 'male' | 'female' | 'other';
  ordering?: string;
  school?: number;
}): Promise<PaginatedResponse<Student>> => {
  const response = await apiClient.get<PaginatedResponse<Student>>(`${BASE_URL}/students/`, { params });
  return response.data;
};

// Create Student
export const createStudent = async (data: any): Promise<Student> => {
  // If a file is included, send as multipart/form-data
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

    const response = await apiClient.post<Student>(`${BASE_URL}/students/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  }

  const response = await apiClient.post<Student>(`${BASE_URL}/students/`, data);
  return response.data;
};

// Get Student Details
export const getStudent = async (id: number): Promise<Student> => {
  const response = await apiClient.get<Student>(`${BASE_URL}/students/${id}/`);
  return response.data;
};

// Update Student (Full)
export const updateStudent = async (id: number, data: any): Promise<Student> => {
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

    const response = await apiClient.put<Student>(`${BASE_URL}/students/${id}/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
  }

  const response = await apiClient.put<Student>(`${BASE_URL}/students/${id}/`, data);
  return response.data;
};

// Update Student (Partial)
export const patchStudent = async (id: number, data: Partial<{
  classroom: number;
  admission_no: string;
  first_name: string;
  last_name: string;
  dob: string;
  gender: 'male' | 'female' | 'other';
  mobile: string;
  address: string;
  parent_guardian_name: string;
  parent_guardian_contact: string;
  enrollment_status: 'active' | 'inactive';
}>): Promise<Student> => {
  const response = await apiClient.patch<Student>(`${BASE_URL}/students/${id}/`, data);
  return response.data;
};

// Delete Student
export const deleteStudent = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/students/${id}/`);
};

// List Active Students
export const listActiveStudents = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<Student>> => {
  const response = await apiClient.get<PaginatedResponse<Student>>(`${BASE_URL}/students/active/`, { params });
  return response.data;
};

// List Inactive Students
export const listInactiveStudents = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<Student>> => {
  const response = await apiClient.get<PaginatedResponse<Student>>(`${BASE_URL}/students/inactive/`, { params });
  return response.data;
};

// Create User Account for Student
export const createStudentUser = async (
  id: number,
  data: CreateUserRequest
): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/students/${id}/create_user/`,
    data
  );
  return response.data;
};

// Get Students by Classroom
export const getStudentsByClassroom = async (
  classroomId: number,
  params?: {
    page?: number;
    page_size?: number;
  }
): Promise<PaginatedResponse<Student>> => {
  const response = await apiClient.get<PaginatedResponse<Student>>(
    `${BASE_URL}/students/by_classroom/`,
    { params: { ...params, classroom: classroomId } }
  );
  return response.data;
};
