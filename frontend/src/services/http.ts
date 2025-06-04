// frontend/src/services/http.ts
import axios from 'axios';

const baseURL = import.meta.env.VITE_API_BASE || '';

export const axiosInstance = axios.create({
  baseURL,
  timeout: 15000,
  withCredentials: true,
});

// 自动添加 Authorization 头
axiosInstance.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// 保持原样的响应拦截器
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => Promise.reject(error)
);
