import { apiClient } from './apiClient';

export async function extractExpiryFromImage(file, scanId = null) {
  const formData = new FormData();
  formData.append('file', file);
  if (scanId !== null && scanId !== undefined) {
    formData.append('scan_id', String(scanId));
  }

  const { data } = await apiClient.post('/api/ocr/expiry', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}
