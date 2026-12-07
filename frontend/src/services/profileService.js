import { apiClient } from './apiClient';

export async function getHealthProfile() {
  const { data } = await apiClient.get('/api/profile');
  return data;
}

export async function updateHealthProfile({ conditions, dietary_preferences }) {
  const payload = { conditions };
  if (dietary_preferences !== undefined) {
    payload.dietary_preferences = dietary_preferences;
  }
  const { data } = await apiClient.put('/api/profile', payload);
  return data;
}

export async function addAllergy({ allergen_name, severity }) {
  const { data } = await apiClient.post('/api/profile/allergies', {
    allergen_name,
    severity,
  });
  return data;
}

export async function deleteAllergy(allergyId) {
  await apiClient.delete(`/api/profile/allergies/${allergyId}`);
}
