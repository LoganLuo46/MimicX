// frontend/src/services/http.ts
import axios from 'axios';

export const axiosInstance = axios.create({
  baseURL: 'http://localhost:5050',
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  }
});

// 自动添加 Authorization 头
axiosInstance.interceptors.request.use(
  (config) => {
    const token = sessionStorage.getItem('token');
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
  (error) => {
    const msg = error?.response?.data?.error ?? error.message;
    return Promise.reject(new Error(msg));
  }
);
