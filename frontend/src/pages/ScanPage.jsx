import { useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { CalendarClock, ScanBarcode } from 'lucide-react';
import { extractApiError } from '../services/apiClient';
import { scanBarcode } from '../services/scanService';
import BarcodeScanner from '../components/scanner/BarcodeScanner';
import ExpiryOcrUpload from '../components/scanner/ExpiryOcrUpload';
import DisclaimerBanner from '../components/layout/DisclaimerBanner';

export default function ScanPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const activeTab = searchParams.get('tab') === 'ocr' ? 'ocr' : 'barcode';
  const navigate = useNavigate();

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleBarcodeDetected = async (barcode) => {
    setError('');
    setLoading(true);
    try {
      const report = await scanBarcode(barcode);
      navigate(`/report/${report.scan_id}`, { state: { report } });
    } catch (err) {
      setError(
        extractApiError(
          err,
          'Unable to retrieve product information for this barcode.'
        )
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div>
        <h1 style={{ fontSize: '1.5rem' }}>Scan Product & Expiry OCR</h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
          Scan a food barcode for personalized health analysis, or upload a package photo to detect its expiry date.
        </p>
      </div>

      <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
        <button
          type="button"
          className={`btn ${activeTab === 'barcode' ? 'btn-primary' : 'btn-outline'}`}
          onClick={() => setSearchParams({})}
        >
          <ScanBarcode size={17} />
          <span>Barcode Scanner</span>
        </button>
        <button
          type="button"
          className={`btn ${activeTab === 'ocr' ? 'btn-primary' : 'btn-outline'}`}
          onClick={() => setSearchParams({ tab: 'ocr' })}
        >
          <CalendarClock size={17} />
          <span>Upload Product Image (OCR)</span>
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {activeTab === 'barcode' ? (
        <BarcodeScanner onBarcodeDetected={handleBarcodeDetected} loading={loading} />
      ) : (
        <ExpiryOcrUpload />
      )}

      <DisclaimerBanner />
    </div>
  );
}
