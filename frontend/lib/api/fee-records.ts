import apiClient from './client';
import { FeeRecord, PaginatedResponse, MarkPaidRequest, MessageResponse } from '@/types';

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000/api/v1/school';

// List All Fee Records
export const listFeeRecords = async (params?: {
  page?: number;
  page_size?: number;
  search?: string;
  student?: number;
  month?: number;
  year?: number;
  paid?: boolean;
  payment_mode?: 'cash' | 'online' | 'cheque' | 'card';
  ordering?: string;
  school?: number;
}): Promise<PaginatedResponse<FeeRecord>> => {
  const response = await apiClient.get<PaginatedResponse<FeeRecord>>(`${BASE_URL}/fee-records/`, { params });
  return response.data;
};

// Create Fee Record
export const createFeeRecord = async (data: {
  student: number;
  month: number;
  year: number;
  academic_year: string;
  total_amount: string;
  fee_components: { [key: string]: number };
  late_fee?: string;
  discount?: string;
  notes?: string;
}): Promise<FeeRecord> => {
  const response = await apiClient.post<FeeRecord>(`${BASE_URL}/fee-records/`, data);
  return response.data;
};

// Get Fee Record Details
export const getFeeRecord = async (id: number): Promise<FeeRecord> => {
  const response = await apiClient.get<FeeRecord>(`${BASE_URL}/fee-records/${id}/`);
  return response.data;
};

// Update Fee Record (Full)
export const updateFeeRecord = async (id: number, data: {
  student: number;
  month: number;
  year: number;
  academic_year: string;
  total_amount: string;
  fee_components: { [key: string]: number };
  late_fee: string;
  discount: string;
  notes: string;
}): Promise<FeeRecord> => {
  const response = await apiClient.put<FeeRecord>(`${BASE_URL}/fee-records/${id}/`, data);
  return response.data;
};

// Update Fee Record (Partial)
export const patchFeeRecord = async (id: number, data: Partial<{
  student: number;
  month: number;
  year: number;
  academic_year: string;
  total_amount: string;
  fee_components: { [key: string]: number };
  late_fee: string;
  discount: string;
  notes: string;
}>): Promise<FeeRecord> => {
  const response = await apiClient.patch<FeeRecord>(`${BASE_URL}/fee-records/${id}/`, data);
  return response.data;
};

// Delete Fee Record
export const deleteFeeRecord = async (id: number): Promise<void> => {
  await apiClient.delete(`${BASE_URL}/fee-records/${id}/`);
};

// List Unpaid Fee Records
export const listUnpaidFeeRecords = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<FeeRecord>> => {
  const response = await apiClient.get<PaginatedResponse<FeeRecord>>(`${BASE_URL}/fee-records/unpaid/`, { params });
  return response.data;
};

// List Paid Fee Records
export const listPaidFeeRecords = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<FeeRecord>> => {
  const response = await apiClient.get<PaginatedResponse<FeeRecord>>(`${BASE_URL}/fee-records/paid/`, { params });
  return response.data;
};

// Mark Fee as Paid
export const markFeeAsPaid = async (
  id: number,
  data: MarkPaidRequest
): Promise<MessageResponse> => {
  const response = await apiClient.post<MessageResponse>(
    `${BASE_URL}/fee-records/${id}/mark_paid/`,
    data
  );
  return response.data;
};

// Get My Fees (for Students)
export const getMyFees = async (params?: {
  page?: number;
  page_size?: number;
}): Promise<PaginatedResponse<FeeRecord>> => {
  const response = await apiClient.get<PaginatedResponse<FeeRecord>>(`${BASE_URL}/fee-records/my-fees/`, { params });
  return response.data;
};

// Generate Monthly Fees (Bulk Create)
export const generateMonthlyFees = async (data: {
  classroom_id: number;
  month: number;
  year: number;
  academic_year: string;
  fee_components: { [key: string]: number };
  late_fee?: number;
  discount?: number;
  notes?: string;
}): Promise<{
  message: string;
  school: string;
  classroom: string;
  month: number;
  year: number;
  academic_year: string;
  created_count: number;
  skipped_count: number;
  created_records: Array<{
    id: number;
    student_id: number;
    student_name: string;
    admission_no: string;
    total_amount: string;
    final_amount: string;
  }>;
  skipped_records: Array<{
    student_id: number;
    student_name: string;
    admission_no: string;
    reason: string;
  }>;
}> => {
  const response = await apiClient.post(`${BASE_URL}/fee-records/generate-monthly/`, data);
  return response.data;
};

// Get Download Link for Fee Receipt
export const getFeeDownloadLink = async (id: number): Promise<{
  download_url: string;
  token: string;
  expires_in: string;
  student_name: string;
  month: number;
  year: number;
}> => {
  const response = await apiClient.get(`${BASE_URL}/fee-records/${id}/download_link/`);
  return response.data;
};
