import apiClient from './client';

export const listVisitors = async (params: any = {}) => {
  const res = await apiClient.get('/visitors/', { params });
  return res.data;
};

export const createVisitor = async (payload: any) => {
  const res = await apiClient.post('/visitors/', payload);
  return res.data;
};

export const updateVisitor = async (id: number, payload: any) => {
  const res = await apiClient.patch(`/visitors/${id}/`, payload);
  return res.data;
};

export const getVisitor = async (id: number) => {
  const res = await apiClient.get(`/visitors/${id}/`);
  return res.data;
};

export default { listVisitors, createVisitor, updateVisitor, getVisitor };
