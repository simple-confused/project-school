import apiClient from './client';
import { SalaryRecord, PaginatedResponse, MarkPaidRequest, MessageResponse } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All Salary Records
export const listSalaryRecords = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  staff?: number;
  month?: number;
  year?: number;
  paid?: boolean;
  payment_mode?: 'cash' | 'online' | 'cheque' | 'bank_transfer';
  ordering?: string;
  school?: number;
}): Promise<PaginatedResponse<SalaryRecord>> => {
  const response = await apiClient.get<PaginatedResponse<SalaryRecord>>(`${BASE_URL}/salary-records/`, { params });
  return response.data;
};

// Create Salary Record
export const createSalaryRecord = async (data: {
  staff: number;
  month: number;
  year: number;
  base_salary: string;
  allowances?: { [key: string]: number };
  deductions?: { [key: string]: number };
  bonuses?: string;
  net_salary: string;
  notes?: string;
}): Promise<SalaryRecord> => {
  const response = await apiClient.post<SalaryRecord>(`${BASE_URL}/salary-records/`, data);
  return response.data;
};

// Get Salary Record Details
export const getSalaryRecord = async (id: number): Promise<SalaryRecord> => {
  const response = await apiClient.get<SalaryRecord>(`${BASE_URL}/salary-records/${id}/`);
  return response.data;
};

// Update Salary Record (Full)
export const updateSalaryRecord = async (id: number, data: {
  staff: number;
  month: number;
  year: number;
  base_salary: string;
  allowances: { [key: string]: number };
  deductions: { [key: string]: number };
  bonuses: string;
  net_salary: string;
  notes: string;
}): Promise<SalaryRecord> => {
  const response = await apiClient.put<SalaryRecord>(`${BASE_URL}/salary-records/${id}/`, data);
  return response.data;
};

// Update Salary Record (Partial)
export const patchSalaryRecord = async (id: number, data: Partial<{
  staff: number;
  month: number;
  year: number;
  base_salary: string;
  allowances: { [key: string]: number };
  deductions: { [key: string]: number };
  bonuses: string;
  net_salary: string;
  notes: string;
}>): Promise<SalaryRecord> => {
  const response = await apiClient.patch<SalaryRecord>(`${BASE_URL}/salary-records/${id}/`, data);
  return response.data;
};

// Delete Salary Record
export const deleteSalaryRecord = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/salary-records/${id}/`);
};

// List Unpaid Salary Records
export const listUnpaidSalaryRecords = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<SalaryRecord>> => {
  const response = await apiClient.get<PaginatedResponse<SalaryRecord>>(`${BASE_URL}/salary-records/unpaid/`, { params });
  return response.data;
};

// List Paid Salary Records
export const listPaidSalaryRecords = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<SalaryRecord>> => {
  const response = await apiClient.get<PaginatedResponse<SalaryRecord>>(`${BASE_URL}/salary-records/paid/`, { params });
  return response.data;
};

// Mark Salary as Paid
export const markSalaryAsPaid = async (
  id: number,
  data: MarkPaidRequest
): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/salary-records/${id}/mark_paid/`,
    data
  );
  return response.data;
};

// Generate Monthly Salaries (Bulk Create)
export const generateMonthlySalaries = async (data: {
  month: number;
  year: number;
}): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/salary-records/generate-monthly/`,
    data
  );
  return response.data;
};

// Get My Salary (for Staff)
export const getMySalary = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<SalaryRecord>> => {
  const response = await apiClient.get<PaginatedResponse<SalaryRecord>>(`${BASE_URL}/salary-records/my-salary/`, { params });
  return response.data;
};

// Get Download Link for Salary Slip
export const getSalaryDownloadLink = async (id: number): Promise<{
  download_url: string;
  token: string;
  expires_in: string;
  staff_name: string;
  month: number;
  year: number;
}> => {
  const response = await apiClient.get(`${BASE_URL}/salary-records/${id}/download_link/`);
  return response.data;
};
