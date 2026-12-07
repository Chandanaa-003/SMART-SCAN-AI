import { apiClient, setStoredToken } from './apiClient';

export async function registerUser({ full_name, email, password }) {
  const { data } = await apiClient.post('/api/auth/register', {
    full_name,
    email,
    password,
  });
  return data;
}

export async function loginUser({ email, password }) {
  const { data } = await apiClient.post('/api/auth/login', {
    email,
    password,
  });
  setStoredToken(data.access_token);
  return data;
}

export async function fetchCurrentUser() {
  const { data } = await apiClient.get('/api/auth/me');
  return data;
}

export function logoutUser() {
  setStoredToken(null);
}
