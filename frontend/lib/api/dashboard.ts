import apiClient from './client';
import {
  SuperuserDashboard,
  SchoolAdminDashboard,
  StaffDashboard,
  StudentDashboard,
} from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// Superuser Dashboard
export const getSuperuserDashboard = async (): Promise<SuperuserDashboard> => {
  const response = await apiClient.get<SuperuserDashboard>(`${BASE_URL}/dashboard/superuser/`);
  return response.data;
};

// School Admin Dashboard
export const getSchoolAdminDashboard = async (): Promise<SchoolAdminDashboard> => {
  const response = await apiClient.get<SchoolAdminDashboard>(`${BASE_URL}/dashboard/school-admin/`);
  return response.data;
};

// Staff Dashboard
export const getStaffDashboard = async (): Promise<StaffDashboard> => {
  const response = await apiClient.get<StaffDashboard>(`${BASE_URL}/dashboard/staff/`);
  return response.data;
};

// Student Dashboard
export const getStudentDashboard = async (): Promise<StudentDashboard> => {
  const response = await apiClient.get<StudentDashboard>(`${BASE_URL}/dashboard/student/`);
  return response.data;
};
