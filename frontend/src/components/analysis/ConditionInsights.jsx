import CategoryBadge from './CategoryBadge';

const CONDITION_LABELS = {
  diabetes: 'Diabetes',
  high_blood_pressure: 'High Blood Pressure',
  high_cholesterol: 'High Cholesterol',
  iron_deficiency: 'Iron Deficiency',
  kidney_disease: 'Kidney Disease (Caution Mode)',
  general_nutrition: 'General Nutrition',
};

export default function ConditionInsights({ conditionInsights }) {
  if (!conditionInsights) return null;
  const insights = conditionInsights.insights || [];

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <div>
        <h3 style={{ fontSize: '1.1rem' }}>Personalized Health Insights</h3>
        <p style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
          Transparent nutritional observations based on your health profile
        </p>
      </div>

      {insights.length === 0 ? (
        <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
          No nutritional insights available for this product record.
        </p>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          {insights.map((item, idx) => (
            <div
              key={`${item.condition}-${item.nutrient}-${idx}`}
              style={{
                border: '1px solid var(--border-light)',
                borderRadius: '10px',
                padding: '12px 14px',
                display: 'flex',
                flexDirection: 'column',
                gap: '6px',
              }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '8px',
                }}
              >
                <div style={{ fontWeight: 600, fontSize: '0.92rem' }}>
                  {CONDITION_LABELS[item.condition] || item.condition}
                  {item.value ? ` • ${item.value}` : ''}
                </div>
                <CategoryBadge category={item.category} />
              </div>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-primary)' }}>
                {item.explanation}
              </p>
              <p style={{ fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                Reference: {item.reference}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
