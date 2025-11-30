import apiClient from './client';
import { Attendance, PaginatedResponse, BulkAttendanceRequest, MessageResponse, MonthlySummaryResponse } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All Attendance Records
export const listAttendanceRecords = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  staff?: number;
  student?: number;
  date?: string;
  status?: 'present' | 'absent' | 'leave' | 'half_day' | 'overtime';
  date_from?: string;
  date_to?: string;
  ordering?: string;
  school?: number;
}): Promise<PaginatedResponse<Attendance>> => {
  const response = await apiClient.get<PaginatedResponse<Attendance>>(`${BASE_URL}/attendance/`, { params });
  return response.data;
};

// Create Attendance Record
export const createAttendanceRecord = async (data: {
  staff: number;
  date: string;
  status: 'present' | 'absent' | 'leave' | 'half_day' | 'overtime';
  hours_worked?: number;
  notes?: string;
}): Promise<Attendance> => {
  const response = await apiClient.post<Attendance>(`${BASE_URL}/attendance/`, data);
  return response.data;
};

// Get Attendance Record Details
export const getAttendanceRecord = async (id: number): Promise<Attendance> => {
  const response = await apiClient.get<Attendance>(`${BASE_URL}/attendance/${id}/`);
  return response.data;
};

// Update Attendance Record (Full)
export const updateAttendanceRecord = async (id: number, data: {
  staff: number;
  date: string;
  status: 'present' | 'absent' | 'leave' | 'half_day' | 'overtime';
  hours_worked: number;
  notes: string;
}): Promise<Attendance> => {
  const response = await apiClient.put<Attendance>(`${BASE_URL}/attendance/${id}/`, data);
  return response.data;
};

// Update Attendance Record (Partial)
export const patchAttendanceRecord = async (id: number, data: Partial<{
  staff: number;
  date: string;
  status: 'present' | 'absent' | 'leave' | 'half_day' | 'overtime';
  hours_worked: number;
  notes: string;
}>): Promise<Attendance> => {
  const response = await apiClient.patch<Attendance>(`${BASE_URL}/attendance/${id}/`, data);
  return response.data;
};

// Delete Attendance Record
export const deleteAttendanceRecord = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/attendance/${id}/`);
};

// Get Today's Attendance
export const getTodayAttendance = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<Attendance>> => {
  const response = await apiClient.get<PaginatedResponse<Attendance>>(`${BASE_URL}/attendance/today/`, { params });
  return response.data;
};

// Bulk Mark Attendance
export const bulkMarkAttendance = async (
  data: BulkAttendanceRequest
): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/attendance/mark_bulk/`,
    data
  );
  return response.data;
};

// Get Monthly Attendance Summary
export const getMonthlyAttendanceSummary = async (params: {
  staff_id?: number;
  month: number;
  year: number;
}): Promise<MonthlySummaryResponse> => {
  const response = await apiClient.get<MonthlySummaryResponse>(
    `${BASE_URL}/attendance/monthly_summary/`,
    { params }
  );
  return response.data;
};

// Get My Attendance (for Staff)
export const getMyAttendance = async (params?: {
  page?: number;
  page_size?: number;
  date_from?: string;
  date_to?: string;
}): Promise<PaginatedResponse<Attendance>> => {
  const response = await apiClient.get<PaginatedResponse<Attendance>>(`${BASE_URL}/attendance/my-attendance/`, { params });
  return response.data;
};
