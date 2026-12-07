import { AlertTriangle, CheckCircle2, HelpCircle, ShieldAlert } from 'lucide-react';

export default function AllergenAlertCard({ allergenAnalysis }) {
  if (!allergenAnalysis) return null;

  const {
    status,
    confirmed_matches = [],
    possible_matches = [],
    insufficient_data_warnings = [],
    limitation_note,
  } = allergenAnalysis;

  return (
    <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <h3 style={{ fontSize: '1.1rem' }}>Allergen Analysis</h3>

      {confirmed_matches.map((match, idx) => (
        <div key={`conf-${idx}`} className="alert alert-error">
          <ShieldAlert size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
          <div>
            <strong>
              Confirmed Allergen: {match.allergen} ({match.severity})
            </strong>
            <div style={{ fontSize: '0.86rem', marginTop: '2px' }}>{match.explanation}</div>
          </div>
        </div>
      ))}

      {possible_matches.map((match, idx) => (
        <div key={`poss-${idx}`} className="alert alert-warning">
          <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
          <div>
            <strong>
              Possible Allergen Match: {match.allergen} ({match.severity})
            </strong>
            <div style={{ fontSize: '0.86rem', marginTop: '2px' }}>{match.explanation}</div>
          </div>
        </div>
      ))}

      {insufficient_data_warnings.map((warning, idx) => (
        <div key={`warn-${idx}`} className="alert alert-muted">
          <HelpCircle size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
          <span>{warning}</span>
        </div>
      ))}

      {confirmed_matches.length === 0 &&
        possible_matches.length === 0 &&
        insufficient_data_warnings.length === 0 && (
          <div className="alert alert-info">
            <CheckCircle2 size={18} style={{ flexShrink: 0, marginTop: '2px' }} />
            <span>
              {status === 'no_user_allergies_configured'
                ? 'No personal allergies configured in your Health Profile.'
                : 'No declared matches found for your saved allergies.'}
            </span>
          </div>
        )}

      {limitation_note && (
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{limitation_note}</p>
      )}
    </div>
  );
}
