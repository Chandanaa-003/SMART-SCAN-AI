import { useEffect, useState } from 'react';
import { CalendarClock, Loader2, Upload } from 'lucide-react';
import { extractApiError } from '../../services/apiClient';
import { extractExpiryFromImage } from '../../services/ocrService';

const MAX_FILE_BYTES = 5 * 1024 * 1024;
const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp'];

const STATUS_BADGE = {
  valid: { label: 'Valid', className: 'badge-potential_benefit' },
  expiring_soon: { label: 'Expiring Soon', className: 'badge-needs_attention' },
  expired: { label: 'Expired', className: 'badge-potential_risk' },
  unreadable: { label: 'Unreadable / Ambiguous', className: 'badge-insufficient_data' },
};

export default function ExpiryOcrUpload({ scanId = null, onOcrComplete = null }) {
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const handleFileChange = (e) => {
    setError('');
    setResult(null);
    const file = e.target.files?.[0];
    if (!file) return;

    if (!ALLOWED_TYPES.includes(file.type)) {
      setError('Unsupported file format. Please select a JPEG, PNG, or WEBP image.');
      return;
    }
    if (file.size > MAX_FILE_BYTES) {
      setError('Image exceeds the 5 MB upload limit.');
      return;
    }

    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const handleExtract = async () => {
    if (!selectedFile) return;
    setLoading(true);
    setError('');
    try {
      const data = await extractExpiryFromImage(selectedFile, scanId);
      setResult(data);
      if (onOcrComplete) onOcrComplete(data);
    } catch (err) {
      setError(extractApiError(err, 'Failed to extract expiry date from image.'));
    } finally {
      setLoading(false);
    }
  };

  const badge = result ? STATUS_BADGE[result.status] || STATUS_BADGE.unreadable : null;

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
        <CalendarClock size={20} color="var(--green-800)" />
        <div>
          <h3 style={{ fontSize: '1.1rem' }}>Expiry Date Detection (OCR)</h3>
          <p style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
            Upload a package photo (JPEG, PNG, WEBP up to 5 MB). Images are processed in memory only.
          </p>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'center' }}>
        <label className="btn btn-outline" style={{ cursor: 'pointer' }}>
          <Upload size={16} />
          <span>{selectedFile ? 'Change Image' : 'Choose Image'}</span>
          <input
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={handleFileChange}
            style={{ display: 'none' }}
          />
        </label>

        {selectedFile && (
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleExtract}
            disabled={loading}
          >
            {loading && <Loader2 size={16} className="spinner" />}
            <span>{loading ? 'Extracting Date...' : 'Extract Expiry Date'}</span>
          </button>
        )}
      </div>

      {previewUrl && (
        <div
          style={{
            borderRadius: '10px',
            border: '1px solid var(--border-light)',
            padding: '8px',
            background: 'var(--bg-muted)',
            maxWidth: 320,
          }}
        >
          <img
            src={previewUrl}
            alt="Uploaded expiry label preview"
            style={{ width: '100%', maxHeight: 200, objectFit: 'contain', borderRadius: '6px' }}
          />
        </div>
      )}

      {error && <div className="alert alert-error">{error}</div>}

      {result && (
        <div
          style={{
            border: '1px solid var(--border-light)',
            borderRadius: '10px',
            padding: '14px',
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '8px' }}>
            <strong>
              {result.extracted_date
                ? `Extracted Date: ${result.extracted_date}`
                : 'No reliable expiry date detected'}
            </strong>
            {badge && <span className={`badge ${badge.className}`}>{badge.label}</span>}
          </div>

          <div style={{ fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
            Precision: <strong>{result.date_precision}</strong> • Confidence:{' '}
            <strong>{result.confidence}</strong>
            {typeof result.days_until_expiry === 'number' &&
              ` • Days remaining: ${result.days_until_expiry}`}
          </div>

          {result.warnings?.length > 0 && (
            <div className="alert alert-warning" style={{ fontSize: '0.84rem' }}>
              {result.warnings.join(' ')}
            </div>
          )}

          {result.raw_text && (
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Raw OCR text: <code>{result.raw_text}</code>
            </div>
          )}

          <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>{result.note}</div>
        </div>
      )}
    </div>
  );
}
