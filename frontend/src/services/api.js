
import axios from 'axios';

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8000/api/v1'
).replace(/\/+$/, '');

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('ifa_access_token');

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;

    if (status === 401) {
      localStorage.removeItem('ifa_access_token');
      localStorage.removeItem('ifa_user');
    }

    const detail = error.response?.data?.detail;

    const message =
      typeof detail === 'string'
        ? detail
        : Array.isArray(detail)
          ? detail.map((item) => item.msg || 'Invalid request').join(', ')
          : error.response?.data?.message ||
            error.message ||
            'An unexpected network error occurred.';

    return Promise.reject(
      Object.assign(new Error(message), {
        status,
        data: error.response?.data,
        originalError: error,
      })
    );
  }
);

export const setAccessToken = (token) => {
  if (token) {
    localStorage.setItem('ifa_access_token', token);
  } else {
    localStorage.removeItem('ifa_access_token');
  }
};

export const getAccessToken = () =>
  localStorage.getItem('ifa_access_token');

export const apiErrorMessage = (error) =>
  error?.message || 'Something went wrong. Please try again.';

export default api;
