import axios from 'axios';
import { toast } from 'react-toastify';

const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
});

apiClient.interceptors.request.use((config) => {
  config.headers['Content-Type'] = 'application/json';
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.message ||
      'An unexpected error occurred';
    toast.error(message);
    return Promise.reject(error);
  }
);

export const submitStore = (data) =>
  apiClient.post('/api/stores/submit', data).then((r) => r.data);

export const submitOffer = (data) =>
  apiClient.post('/api/offers/submit', data).then((r) => r.data);

export const submitCampaign = (data) =>
  apiClient.post('/api/campaigns/submit', data).then((r) => r.data);

export const getStores = (page = 1, limit = 20, status = null) => {
  const params = { page, limit };
  if (status) params.status = status;
  return apiClient.get('/api/stores', { params }).then((r) => r.data);
};

export const getOffers = (page = 1, limit = 20, storeId = null) => {
  const params = { page, limit };
  if (storeId) params.store_id = storeId;
  return apiClient.get('/api/offers', { params }).then((r) => r.data);
};

export const getCampaigns = (page = 1, limit = 20) =>
  apiClient.get('/api/campaigns', { params: { page, limit } }).then((r) => r.data);

export const getJobStatus = (jobId) =>
  apiClient.get(`/api/jobs/${jobId}`).then((r) => r.data);

export const checkAuthStatus = () =>
  apiClient.get('/auth/status').then((r) => r.data);

export const getHealth = () =>
  apiClient.get('/health').then((r) => r.data);

export const getSubmissions = (page = 1, limit = 20, filters = {}) => {
  const params = { page, limit, ...filters };
  return apiClient.get('/api/submissions', { params }).then((r) => r.data);
};

export default apiClient;
