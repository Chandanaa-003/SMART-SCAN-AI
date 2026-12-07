import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { CalendarClock, Loader2, Trash2 } from 'lucide-react';
import { extractApiError } from '../services/apiClient';
import { deleteScanRecord, getScanHistory } from '../services/scanService';
import CategoryBadge from '../components/analysis/CategoryBadge';

export default function HistoryPage() {
  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHistory = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await getScanHistory(30, 0);
      setItems(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(extractApiError(err, 'Unable to load scan history.'));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleDelete = async (scanId) => {
    setError('');
    try {
      await deleteScanRecord(scanId);
      setItems((prev) => prev.filter((item) => item.scan_id !== scanId));
      setTotal((prev) => Math.max(0, prev - 1));
    } catch (err) {
      setError(extractApiError(err, 'Unable to delete scan record.'));
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <h1 style={{ fontSize: '1.5rem' }}>Scan History</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
            {total} saved product {total === 1 ? 'report' : 'reports'}
          </p>
        </div>
        <Link to="/scan" className="btn btn-primary">
          New Scan
        </Link>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--text-secondary)' }}>
          <Loader2 size={18} className="spinner" />
          <span>Loading scan history...</span>
        </div>
      ) : items.length === 0 ? (
        <div className="card">
          <p style={{ color: 'var(--text-muted)' }}>
            You have no saved scans yet. <Link to="/scan">Scan your first product</Link>.
          </p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          {items.map((item) => (
            <div
              key={item.scan_id}
              className="card card-interactive"
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                flexWrap: 'wrap',
                gap: '14px',
              }}
            >
              <Link
                to={`/report/${item.scan_id}`}
                style={{ flex: 1, minWidth: 220, color: 'inherit', textDecoration: 'none' }}
              >
                <div style={{ fontWeight: 700, fontSize: '1.02rem' }}>
                  {item.product_name || `Barcode ${item.barcode}`}
                </div>
                <div style={{ fontSize: '0.84rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                  {item.brand || 'Unknown brand'} • {item.barcode} •{' '}
                  {new Date(item.scanned_at).toLocaleString()}
                </div>
                {item.extracted_expiry_date && (
                  <div style={{ fontSize: '0.82rem', color: 'var(--green-800)', marginTop: '4px', display: 'inline-flex', alignItems: 'center', gap: '5px' }}>
                    <CalendarClock size={13} />
                    <span>Expiry: {item.extracted_expiry_date}</span>
                  </div>
                )}
              </Link>

              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
                  {item.estimated_score !== null ? `${item.estimated_score}/100` : 'Score N/A'}
                </span>
                <CategoryBadge category={item.overall_category} />
                <button
                  type="button"
                  className="btn btn-danger"
                  onClick={() => handleDelete(item.scan_id)}
                  style={{ padding: '7px 10px' }}
                  aria-label="Delete scan record"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
