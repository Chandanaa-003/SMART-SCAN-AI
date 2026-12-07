import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  CalendarClock,
  HeartPulse,
  ScanBarcode,
  ShieldAlert,
  Upload,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { extractApiError } from '../services/apiClient';
import { getHealthProfile } from '../services/profileService';
import { getScanHistory } from '../services/scanService';
import CategoryBadge from '../components/analysis/CategoryBadge';
import DisclaimerBanner from '../components/layout/DisclaimerBanner';

export default function DashboardPage() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [recentScans, setRecentScans] = useState([]);
  const [totalScans, setTotalScans] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    Promise.all([getHealthProfile(), getScanHistory(5, 0)])
      .then(([prof, hist]) => {
        if (!active) return;
        setProfile(prof);
        setRecentScans(hist.items || []);
        setTotalScans(hist.total || 0);
      })
      .catch((err) => {
        if (!active) return;
        setError(extractApiError(err, 'Unable to load dashboard summary from backend.'));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '22px' }}>
      {/* Hero Banner */}
      <section
        className="card"
        style={{
          background: 'linear-gradient(135deg, #14532d 0%, #166534 65%, #15803d 100%)',
          color: '#ffffff',
          border: 'none',
          padding: '28px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px',
        }}
      >
        <div style={{ fontSize: '0.85rem', fontWeight: 600, opacity: 0.9 }}>
          Welcome back{user?.full_name ? `, ${user.full_name}` : ''}
        </div>
        <h1 style={{ color: '#ffffff', fontSize: 'clamp(1.6rem, 3vw, 2.2rem)' }}>
          Scan Smart. Eat Better.
        </h1>
        <p style={{ maxWidth: 680, color: '#dcfce7', fontSize: '0.98rem' }}>
          SmartScan AI retrieves real packaged-food nutrition and ingredient data from Open Food
          Facts, checks for your personal allergens, evaluates nutritional relevance for your health
          conditions, and extracts expiry dates via in-memory OCR.
        </p>

        <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap', marginTop: '4px' }}>
          <Link
            to="/scan"
            className="btn"
            style={{ background: '#ffffff', color: 'var(--green-900)' }}
          >
            <ScanBarcode size={18} />
            <span>Scan Product</span>
          </Link>
          <Link
            to="/scan?tab=ocr"
            className="btn"
            style={{
              background: 'rgba(255,255,255,0.14)',
              color: '#ffffff',
              borderColor: 'rgba(255,255,255,0.35)',
            }}
          >
            <Upload size={18} />
            <span>Upload Product Image</span>
          </Link>
        </div>
      </section>

      {/* Summary Cards */}
      {error && <div className="alert alert-error">{error}</div>}
      <section className="grid-3">
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>
              Total Scans
            </span>
            <ScanBarcode size={18} color="var(--green-700)" />
          </div>
          <div style={{ fontSize: '1.8rem', fontWeight: 700, marginTop: '8px' }}>
            {loading ? '...' : totalScans}
          </div>
          <Link to="/history" style={{ fontSize: '0.84rem', display: 'inline-flex', alignItems: 'center', gap: '4px', marginTop: '6px' }}>
            View scan history <ArrowRight size={14} />
          </Link>
        </div>

        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>
              Saved Allergies
            </span>
            <ShieldAlert size={18} color="var(--green-700)" />
          </div>
          <div style={{ fontSize: '1.8rem', fontWeight: 700, marginTop: '8px' }}>
            {profile ? profile.allergies.length : '—'}
          </div>
          <Link to="/profile" style={{ fontSize: '0.84rem', display: 'inline-flex', alignItems: 'center', gap: '4px', marginTop: '6px' }}>
            Manage allergies <ArrowRight size={14} />
          </Link>
        </div>

        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.88rem', fontWeight: 600 }}>
              Health Conditions
            </span>
            <HeartPulse size={18} color="var(--green-700)" />
          </div>
          <div style={{ fontSize: '1.8rem', fontWeight: 700, marginTop: '8px' }}>
            {profile ? profile.conditions.length : '—'}
          </div>
          <Link to="/profile" style={{ fontSize: '0.84rem', display: 'inline-flex', alignItems: 'center', gap: '4px', marginTop: '6px' }}>
            Update health profile <ArrowRight size={14} />
          </Link>
        </div>
      </section>

      {/* Recent Scans */}
      <section className="card" style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h2 style={{ fontSize: '1.15rem' }}>Recent Product Scans</h2>
          <Link to="/history" style={{ fontSize: '0.88rem', fontWeight: 600 }}>
            See all
          </Link>
        </div>

        {recentScans.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.92rem' }}>
            No products scanned yet. Click <strong>Scan Product</strong> above to analyze your first item.
          </p>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {recentScans.map((item) => (
              <Link
                key={item.scan_id}
                to={`/report/${item.scan_id}`}
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '12px',
                  padding: '12px 14px',
                  borderRadius: '10px',
                  border: '1px solid var(--border-light)',
                  color: 'inherit',
                  textDecoration: 'none',
                }}
              >
                <div>
                  <div style={{ fontWeight: 600 }}>
                    {item.product_name || `Barcode ${item.barcode}`}
                  </div>
                  <div style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                    {item.brand || 'Unknown brand'} • {item.barcode}
                    {item.extracted_expiry_date && (
                      <span style={{ marginLeft: '8px', display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                        <CalendarClock size={12} /> Exp: {item.extracted_expiry_date}
                      </span>
                    )}
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <span style={{ fontSize: '0.86rem', fontWeight: 600, color: 'var(--text-secondary)' }}>
                    {item.estimated_score !== null ? `Score: ${item.estimated_score}/100` : 'Score: N/A'}
                  </span>
                  <CategoryBadge category={item.overall_category} />
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      <DisclaimerBanner />
    </div>
  );
}
