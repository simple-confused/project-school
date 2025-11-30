import api from './client';

export interface SystemSettings {
  id: number;
  monthly_subscription_amount: number;
  trial_period_days: number;
  payment_qr_code?: string;
  payment_qr_code_url?: string;
  payment_upi_id?: string;
  support_email: string;
  support_mobile: string;
  support_address: string;
  tutorial_video?: string;
  tutorial_video_url?: string;
  updated_at: string;
  updated_by?: number;
}

// Get system settings (public)
export const getSystemSettings = async (): Promise<SystemSettings> => {
  const response = await api.get('/settings/');
  return response.data;
};

// Update system settings (superuser only)
export const updateSystemSettings = async (data: Partial<SystemSettings> | FormData): Promise<SystemSettings> => {
  let formData: FormData;
  
  if (data instanceof FormData) {
    formData = data;
  } else {
    formData = new FormData();
    Object.entries(data).forEach(([key, value]) => {
      if (value !== null && value !== undefined) {
        formData.append(key, value.toString());
      }
    });
  }
  
  const response = await api.patch('/settings/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data.data;
};
