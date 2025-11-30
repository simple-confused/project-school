import apiClient from './client';
import { ClassRoom, PaginatedResponse, Student } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All ClassRooms
export const listClassRooms = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  ordering?: string;
  school?: number;
}): Promise<PaginatedResponse<ClassRoom>> => {
  const response = await apiClient.get<PaginatedResponse<ClassRoom>>(`${BASE_URL}/classrooms/`, { params });
  return response.data;
};

// Create ClassRoom
export const createClassRoom = async (data: {
  name: string;
  section: string;
}): Promise<ClassRoom> => {
  const response = await apiClient.post<ClassRoom>(`${BASE_URL}/classrooms/`, data);
  return response.data;
};

// Get ClassRoom Details
export const getClassRoom = async (id: number): Promise<ClassRoom> => {
  const response = await apiClient.get<ClassRoom>(`${BASE_URL}/classrooms/${id}/`);
  return response.data;
};

// Update ClassRoom (Full)
export const updateClassRoom = async (id: number, data: {
  name: string;
  section: string;
}): Promise<ClassRoom> => {
  const response = await apiClient.put<ClassRoom>(`${BASE_URL}/classrooms/${id}/`, data);
  return response.data;
};

// Update ClassRoom (Partial)
export const patchClassRoom = async (id: number, data: Partial<{
  name: string;
  section: string;
}>): Promise<ClassRoom> => {
  const response = await apiClient.patch<ClassRoom>(`${BASE_URL}/classrooms/${id}/`, data);
  return response.data;
};

// Delete ClassRoom
export const deleteClassRoom = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/classrooms/${id}/`);
};

// List ClassRooms with Students
export const listClassRoomsWithStudents = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<ClassRoom>> => {
  const response = await apiClient.get<PaginatedResponse<ClassRoom>>(`${BASE_URL}/classrooms/with_students/`, { params });
  return response.data;
};

// List Empty ClassRooms
export const listEmptyClassRooms = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<ClassRoom>> => {
  const response = await apiClient.get<PaginatedResponse<ClassRoom>>(`${BASE_URL}/classrooms/empty/`, { params });
  return response.data;
};

// Get ClassRoom Students
export const getClassRoomStudents = async (id: number, params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<Student>> => {
  const response = await apiClient.get<PaginatedResponse<Student>>(`${BASE_URL}/classrooms/${id}/students/`, { params });
  return response.data;
};
