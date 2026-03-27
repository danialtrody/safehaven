import axios from 'axios';
import { triggerUnauthorized } from './authCallback';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Transform FastAPI { detail: string } errors into plain Error objects.
// On 401, trigger logout + redirect to login.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) {
      triggerUnauthorized();
      return Promise.reject(error);
    }
    const detail = error?.response?.data?.detail;
    if (detail) {
      return Promise.reject(new Error(typeof detail === 'string' ? detail : JSON.stringify(detail)));
    }
    return Promise.reject(error);
  }
);

export default api;
