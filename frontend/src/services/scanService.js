import { apiClient } from './apiClient';

export async function scanBarcode(barcode) {
  const { data } = await apiClient.post('/api/scan/barcode', { barcode });
  return data;
}

export async function getScanHistory(limit = 20, offset = 0) {
  const { data } = await apiClient.get('/api/history', {
    params: { limit, offset },
  });
  return data;
}

export async function getScanDetail(scanId) {
  const { data } = await apiClient.get(`/api/history/${scanId}`);
  return data;
}

export async function deleteScanRecord(scanId) {
  await apiClient.delete(`/api/history/${scanId}`);
}
