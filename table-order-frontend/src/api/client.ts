import axios from 'axios';

const api = axios.create({ baseURL: '/api' });

const AUTH_PATHS = ['/auth/signup', '/auth/admin/login', '/auth/table'];

api.interceptors.request.use((config) => {
  const isAuthRequest = AUTH_PATHS.some((p) => config.url?.includes(p));
  if (isAuthRequest) return config;

  const adminToken = localStorage.getItem('admin_token');
  const tableToken = localStorage.getItem('table_token');
  const token = config.url?.includes('/orders') || config.url?.includes('/calls')
    ? (tableToken || adminToken)
    : adminToken;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => Promise.reject(err)
);

export default api;
