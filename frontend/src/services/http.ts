import axios from 'axios';

const baseURL = process.env.VITE_API_BASE || '';

export const axiosInstance = axios.create({
  baseURL,
  timeout: 15000,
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