import axios, { type AxiosError, type InternalAxiosRequestConfig } from 'axios';
import { triggerUnauthorized } from './authCallback';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

/** FastAPI: `{ detail: string | object | array }`; some APIs use `message`. */
export function getApiErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data = error.response?.data as { detail?: unknown; message?: string } | undefined;
    const detail = data?.detail;
    if (typeof detail === 'string' && detail.trim()) return detail;
    if (Array.isArray(detail)) {
      return detail
        .map((item) => {
          if (typeof item === 'string') return item;
          if (item && typeof item === 'object' && 'msg' in item) {
            return String((item as { msg: string }).msg);
          }
          return JSON.stringify(item);
        })
        .filter(Boolean)
        .join(', ');
    }
    if (detail != null && typeof detail === 'object') {
      return JSON.stringify(detail);
    }
    if (typeof data?.message === 'string' && data.message.trim()) return data.message;
  }
  if (error instanceof Error && error.message) return error.message;
  return 'Request failed';
}

function isLoginPostRequest(config: InternalAxiosRequestConfig | undefined): boolean {
  if (!config?.url) return false;
  const method = (config.method ?? 'get').toLowerCase();
  if (method !== 'post') return false;
  const url = config.url;
  return /\/auth\/login\/?(\?.*)?$/.test(url) || url.endsWith('/auth/login');
}

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    const status = error.response?.status;
    const message = getApiErrorMessage(error);

    if (status === 401) {
      if (!isLoginPostRequest(error.config)) {
        triggerUnauthorized();
      }
      return Promise.reject(new Error(message));
    }

    return Promise.reject(new Error(message));
  },
);

export default api;
