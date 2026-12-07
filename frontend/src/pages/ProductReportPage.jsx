import { useEffect, useMemo, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import { ArrowLeft, CalendarClock, Loader2, Package } from 'lucide-react';
import { extractApiError } from '../services/apiClient';
import { getHealthProfile } from '../services/profileService';
import { getScanDetail } from '../services/scanService';
import AllergenAlertCard from '../components/analysis/AllergenAlertCard';
import CategoryBadge from '../components/analysis/CategoryBadge';
import ConditionInsights from '../components/analysis/ConditionInsights';
import HealthScoreCard from '../components/analysis/HealthScoreCard';
import NutritionTable from '../components/analysis/NutritionTable';
import DisclaimerBanner from '../components/layout/DisclaimerBanner';
import ExpiryOcrUpload from '../components/scanner/ExpiryOcrUpload';

const PREFERENCE_KEYWORDS = {
  vegan: ['milk', 'dairy', 'whey', 'casein', 'egg', 'honey', 'gelatin', 'meat', 'beef', 'pork', 'chicken', 'fish'],
  vegetarian: ['gelatin', 'meat', 'beef', 'pork', 'chicken', 'fish', 'anchovy', 'lard', 'rennet'],
  'gluten-free': ['wheat', 'barley', 'rye', 'malt', 'spelt', 'gluten'],
  'dairy-free': ['milk', 'dairy', 'whey', 'casein', 'lactose', 'butter', 'cheese', 'cream'],
};

export default function ProductReportPage() {
  const { scanId } = useParams();
  const location = useLocation();
  const initialReport = location.state?.report || null;

  const [report, setReport] = useState(initialReport);
  const [dietaryPrefs, setDietaryPrefs] = useState([]);
  const [loading, setLoading] = useState(!initialReport);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    if (!initialReport || String(initialReport.scan_id) !== String(scanId)) {
      setLoading(true);
      getScanDetail(scanId)
        .then((data) => {
          if (active) setReport(data);
        })
        .catch((err) => {
          if (active) setError(extractApiError(err, 'Unable to load scan report.'));
        })
        .finally(() => {
          if (active) setLoading(false);
        });
    }

    getHealthProfile()
      .then((prof) => {
        if (active) setDietaryPrefs(prof.dietary_preferences || []);
      })
      .catch(() => {});

    return () => {
      active = false;
    };
  }, [scanId, initialReport]);

  const preferenceChecks = useMemo(() => {
    if (!report || dietaryPrefs.length === 0) return [];
    const ingText = (report.product?.ingredients_text || '').toLowerCase();
    return dietaryPrefs.map((pref) => {
      const key = pref.toLowerCase();
      if (!ingText) {
        return { pref, status: 'insufficient_data', note: 'Ingredient list missing; cannot verify.' };
      }
      const flaggedTerms = PREFERENCE_KEYWORDS[key] || [];
      const found = flaggedTerms.filter((term) => new RegExp(`\\b${term}\\b`, 'i').test(ingText));
      if (found.length > 0) {
        return {
          pref,
          status: 'potential_risk',
          note: `Contains ingredients that may conflict with ${pref}: ${found.join(', ')}.`,
        };
      }
      if (flaggedTerms.length === 0) {
        return {
          pref,
          status: 'insufficient_data',
          note: `Custom preference "${pref}" — please review the ingredient list manually.`,
        };
      }
      return {
        pref,
        status: 'potential_benefit',
        note: `No common conflicting ingredients detected for ${pref} in declared text.`,
      };
    });
  }, [report, dietaryPrefs]);

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--text-secondary)' }}>
        <Loader2 size={18} className="spinner" />
        <span>Loading product report...</span>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
        <div className="alert alert-error">{error || 'Report not found.'}</div>
        <Link to="/scan" className="btn btn-outline" style={{ width: 'fit-content' }}>
          <ArrowLeft size={16} />
          <span>Back to Scanner</span>
        </Link>
      </div>
    );
  }

  const {
    product,
    nutrition,
    allergen_analysis,
    condition_insights,
    health_score,
    missing_data_warnings = [],
    overall_category,
    extracted_expiry_date,
    disclaimer,
  } = report;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '10px' }}>
        <Link to="/history" className="btn btn-outline" style={{ padding: '8px 14px' }}>
          <ArrowLeft size={16} />
          <span>Back to History</span>
        </Link>
        <CategoryBadge category={overall_category} />
      </div>

      {/* Product Header Card */}
      <div className="card" style={{ display: 'flex', gap: '20px', flexWrap: 'wrap', alignItems: 'flex-start' }}>
        <div
          style={{
            width: 112,
            height: 112,
            borderRadius: '12px',
            border: '1px solid var(--border-light)',
            background: 'var(--bg-muted)',
            display: 'grid',
            placeItems: 'center',
            overflow: 'hidden',
            flexShrink: 0,
          }}
        >
          {product.image_url ? (
            <img
              src={product.image_url}
              alt={product.product_name || product.barcode}
              style={{ width: '100%', height: '100%', objectFit: 'contain' }}
            />
          ) : (
            <Package size={36} color="var(--text-muted)" />
          )}
        </div>

        <div style={{ flex: 1, minWidth: 240, display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <h1 style={{ fontSize: '1.45rem' }}>
            {product.product_name || 'Unnamed Product'}
          </h1>
          <div style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
            {product.brands || 'Unknown brand'}
            {product.quantity ? ` • ${product.quantity}` : ''} • Barcode:{' '}
            <code>{product.barcode}</code>
          </div>

          {extracted_expiry_date && (
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', fontSize: '0.88rem', color: 'var(--green-800)', fontWeight: 600 }}>
              <CalendarClock size={15} />
              <span>Saved Expiry Date: {extracted_expiry_date}</span>
            </div>
          )}

          <div style={{ marginTop: '6px', fontSize: '0.9rem' }}>
            <strong>Ingredients: </strong>
            <span style={{ color: 'var(--text-secondary)' }}>
              {product.ingredients_text || 'Not reported in Open Food Facts.'}
            </span>
          </div>

          {(product.allergens || product.traces) && (
            <div style={{ fontSize: '0.86rem', color: 'var(--text-secondary)' }}>
              {product.allergens && (
                <span>
                  <strong>Declared Allergens:</strong> {product.allergens}{' '}
                </span>
              )}
              {product.traces && (
                <span>
                  <strong>• Traces:</strong> {product.traces}
                </span>
              )}
            </div>
          )}
        </div>
      </div>

      {missing_data_warnings.length > 0 && (
        <div className="alert alert-warning" style={{ flexDirection: 'column', gap: '4px' }}>
          <strong>Incomplete Product Data Warning</strong>
          {missing_data_warnings.map((w, idx) => (
            <span key={idx} style={{ fontSize: '0.88rem' }}>
              • {w}
            </span>
          ))}
        </div>
      )}

      <div className="grid-2">
        <AllergenAlertCard allergenAnalysis={allergen_analysis} />
        <HealthScoreCard healthScore={health_score} />
      </div>

      {preferenceChecks.length > 0 && (
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <h3 style={{ fontSize: '1.08rem' }}>Dietary Preference Check</h3>
          {preferenceChecks.map((item) => (
            <div
              key={item.pref}
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: '12px',
                flexWrap: 'wrap',
                padding: '10px 12px',
                borderRadius: '10px',
                border: '1px solid var(--border-light)',
              }}
            >
              <div>
                <strong style={{ textTransform: 'capitalize' }}>{item.pref}</strong>
                <div style={{ fontSize: '0.86rem', color: 'var(--text-secondary)' }}>{item.note}</div>
              </div>
              <CategoryBadge category={item.status} />
            </div>
          ))}
        </div>
      )}

      <ConditionInsights conditionInsights={condition_insights} />
      <NutritionTable nutrition={nutrition} />

      <ExpiryOcrUpload
        scanId={report.scan_id}
        onOcrComplete={(ocrData) => {
          if (ocrData?.extracted_date) {
            setReport((prev) =>
              prev ? { ...prev, extracted_expiry_date: ocrData.extracted_date } : prev
            );
          }
        }}
      />

      <DisclaimerBanner text={disclaimer} />
    </div>
  );
}
