import axios from 'axios';

const baseURL = import.meta.env.VITE_API_BASE || '';

export const axiosInstance = axios.create({
  baseURL,
  timeout: 15000,
  withCredentials: true, // 如果你使用 JWT + cookie 登录，建议加上
});

// Request interceptor
axiosInstance.interceptors.request.use(
  (config) => config,
  (error) => Promise.reject(error)
);

// Response interceptor
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(error)
);
