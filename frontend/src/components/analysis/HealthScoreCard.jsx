import { Info } from 'lucide-react';
import CategoryBadge from './CategoryBadge';

export default function HealthScoreCard({ healthScore }) {
  if (!healthScore) return null;

  const { score, category, score_factors = [], unavailable_reason, disclaimer } =
    healthScore;

  const hasScore = typeof score === 'number';
  const radius = 48;
  const circumference = 2 * Math.PI * radius;
  const progress = hasScore ? Math.max(0, Math.min(100, score)) : 0;
  const strokeDashoffset = circumference - (progress / 100) * circumference;

  const strokeColor =
    category === 'potential_benefit'
      ? '#16a34a'
      : category === 'needs_attention'
        ? '#d97706'
        : category === 'potential_risk'
          ? '#dc2626'
          : '#94a3b8';

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '10px',
        }}
      >
        <div>
          <h3 style={{ fontSize: '1.1rem' }}>Estimated Nutrition Score</h3>
          <p style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
            Informational estimate only — not a medical assessment
          </p>
        </div>
        <CategoryBadge category={category} />
      </div>

      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '24px',
          flexWrap: 'wrap',
        }}
      >
        <div style={{ position: 'relative', width: 120, height: 120, flexShrink: 0 }}>
          <svg width="120" height="120" viewBox="0 0 120 120">
            <circle
              cx="60"
              cy="60"
              r={radius}
              fill="none"
              stroke="var(--border-light)"
              strokeWidth="10"
            />
            {hasScore && (
              <circle
                cx="60"
                cy="60"
                r={radius}
                fill="none"
                stroke={strokeColor}
                strokeWidth="10"
                strokeLinecap="round"
                strokeDasharray={circumference}
                strokeDashoffset={strokeDashoffset}
                transform="rotate(-90 60 60)"
                style={{ transition: 'stroke-dashoffset 500ms ease' }}
              />
            )}
          </svg>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <span style={{ fontSize: '1.6rem', fontWeight: 700 }}>
              {hasScore ? score : 'N/A'}
            </span>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
              {hasScore ? 'out of 100' : 'Unavailable'}
            </span>
          </div>
        </div>

        <div style={{ flex: 1, minWidth: 220 }}>
          {!hasScore ? (
            <div className="alert alert-muted">
              <Info size={16} style={{ flexShrink: 0, marginTop: '2px' }} />
              <span>
                {unavailable_reason ||
                  'Essential nutritional data is missing; score cannot be estimated.'}
              </span>
            </div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {score_factors.map((item, idx) => (
                <div
                  key={`${item.factor}-${idx}`}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'baseline',
                    gap: '12px',
                    padding: '6px 10px',
                    borderRadius: '8px',
                    background: 'var(--bg-muted)',
                    fontSize: '0.88rem',
                  }}
                >
                  <span>{item.reason}</span>
                  <strong
                    style={{
                      color:
                        item.impact > 0 && item.factor !== 'baseline'
                          ? 'var(--green-700)'
                          : item.impact < 0
                            ? '#b91c1c'
                            : 'var(--text-primary)',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {item.factor === 'baseline'
                      ? item.impact
                      : item.impact > 0
                        ? `+${item.impact}`
                        : item.impact}
                  </strong>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {disclaimer && (
        <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{disclaimer}</div>
      )}
    </div>
  );
}
