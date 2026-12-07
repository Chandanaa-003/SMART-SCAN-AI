export default function NutritionTable({ nutrition }) {
  if (!nutrition) return null;
  const rows = Object.values(nutrition);

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
      <div>
        <h3 style={{ fontSize: '1.1rem' }}>Nutritional Information (per 100g / 100ml)</h3>
        <p style={{ fontSize: '0.84rem', color: 'var(--text-muted)' }}>
          Missing values are explicitly marked as not reported—never assumed zero.
        </p>
      </div>

      <div className="table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Nutrient</th>
              <th>Normalized Value</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((item) => (
              <tr key={item.key}>
                <td style={{ fontWeight: 500 }}>{item.label}</td>
                <td>
                  {item.value !== null && item.value !== undefined ? (
                    <strong>
                      {item.value} {item.unit}
                    </strong>
                  ) : (
                    <span style={{ color: 'var(--text-muted)' }}>Not reported</span>
                  )}
                </td>
                <td style={{ fontSize: '0.82rem', color: 'var(--text-muted)' }}>
                  {item.derived_note ||
                    (item.original_value !== null &&
                    item.original_unit &&
                    item.original_unit.toLowerCase() !== item.unit.toLowerCase()
                      ? `Original: ${item.original_value} ${item.original_unit}`
                      : '—')}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
