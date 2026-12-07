import { useEffect, useState } from 'react';
import { Loader2, Plus, Save, Trash2 } from 'lucide-react';
import { extractApiError } from '../services/apiClient';
import {
  addAllergy,
  deleteAllergy,
  getHealthProfile,
  updateHealthProfile,
} from '../services/profileService';
import DisclaimerBanner from '../components/layout/DisclaimerBanner';

const CONDITION_OPTIONS = [
  { code: 'diabetes', label: 'Diabetes', hint: 'Monitors sugars, carbohydrates, and dietary fibre' },
  { code: 'high_blood_pressure', label: 'High Blood Pressure', hint: 'Monitors sodium and salt levels' },
  { code: 'high_cholesterol', label: 'High Cholesterol', hint: 'Monitors saturated fat and trans fat' },
  { code: 'iron_deficiency', label: 'Iron Deficiency', hint: 'Displays informational iron content' },
  { code: 'kidney_disease', label: 'Kidney Disease (Caution Mode)', hint: 'Surfaces sodium, potassium, phosphorus, and protein without universal limits' },
];

export default function HealthProfilePage() {
  const [conditions, setConditions] = useState([]);
  const [dietaryText, setDietaryText] = useState('');
  const [allergies, setAllergies] = useState([]);

  const [newAllergen, setNewAllergen] = useState('');
  const [newSeverity, setNewSeverity] = useState('moderate');

  const [loading, setLoading] = useState(true);
  const [savingProfile, setSavingProfile] = useState(false);
  const [addingAllergy, setAddingAllergy] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    getHealthProfile()
      .then((data) => {
        if (!active) return;
        setConditions(data.conditions || []);
        setDietaryText((data.dietary_preferences || []).join(', '));
        setAllergies(data.allergies || []);
      })
      .catch((err) => {
        if (!active) return;
        setError(extractApiError(err, 'Failed to load health profile.'));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const toggleCondition = (code) => {
    setConditions((prev) =>
      prev.includes(code) ? prev.filter((c) => c !== code) : [...prev, code]
    );
  };

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setSavingProfile(true);
    setError('');
    setMessage('');

    const prefs = dietaryText
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean);

    try {
      const updated = await updateHealthProfile({
        conditions,
        dietary_preferences: prefs,
      });
      setConditions(updated.conditions || []);
      setDietaryText((updated.dietary_preferences || []).join(', '));
      setMessage('Health profile saved successfully.');
    } catch (err) {
      setError(extractApiError(err, 'Failed to save health profile.'));
    } finally {
      setSavingProfile(false);
    }
  };

  const handleAddAllergy = async (e) => {
    e.preventDefault();
    if (!newAllergen.trim()) return;
    setAddingAllergy(true);
    setError('');
    setMessage('');

    try {
      const created = await addAllergy({
        allergen_name: newAllergen.trim(),
        severity: newSeverity,
      });
      setAllergies((prev) => [...prev, created]);
      setNewAllergen('');
      setMessage(`Added allergy "${created.display_name}".`);
    } catch (err) {
      setError(extractApiError(err, 'Unable to add allergy.'));
    } finally {
      setAddingAllergy(false);
    }
  };

  const handleDeleteAllergy = async (id) => {
    setError('');
    setMessage('');
    try {
      await deleteAllergy(id);
      setAllergies((prev) => prev.filter((a) => a.id !== id));
    } catch (err) {
      setError(extractApiError(err, 'Failed to remove allergy.'));
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--text-secondary)' }}>
        <Loader2 size={18} className="spinner" />
        <span>Loading your health profile...</span>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div>
        <h1 style={{ fontSize: '1.5rem' }}>Health Profile & Preferences</h1>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.92rem' }}>
          Configure your existing health conditions, food allergies, and optional dietary preferences.
        </p>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {message && <div className="alert alert-info">{message}</div>}

      <div className="grid-2">
        {/* Conditions & Optional Dietary Preferences */}
        <form onSubmit={handleSaveProfile} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h2 style={{ fontSize: '1.12rem' }}>Health Conditions & Dietary Preferences</h2>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {CONDITION_OPTIONS.map((opt) => {
              const checked = conditions.includes(opt.code);
              return (
                <label
                  key={opt.code}
                  style={{
                    display: 'flex',
                    alignItems: 'flex-start',
                    gap: '10px',
                    padding: '10px 12px',
                    borderRadius: '10px',
                    border: `1px solid ${checked ? 'var(--green-700)' : 'var(--border-light)'}`,
                    background: checked ? 'var(--green-50)' : 'var(--bg-surface)',
                    cursor: 'pointer',
                  }}
                >
                  <input
                    type="checkbox"
                    checked={checked}
                    onChange={() => toggleCondition(opt.code)}
                    style={{ marginTop: '3px', accentColor: 'var(--green-900)' }}
                  />
                  <div>
                    <div style={{ fontWeight: 600, fontSize: '0.94rem' }}>{opt.label}</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{opt.hint}</div>
                  </div>
                </label>
              );
            })}
          </div>

          <div>
            <label className="field-label" htmlFor="dietary-prefs">
              Dietary Preferences & Food Restrictions (Optional, comma-separated)
            </label>
            <input
              id="dietary-prefs"
              type="text"
              className="input"
              value={dietaryText}
              onChange={(e) => setDietaryText(e.target.value)}
              placeholder="e.g. vegetarian, low-sodium, no added sugar"
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={savingProfile}>
            {savingProfile ? <Loader2 size={16} className="spinner" /> : <Save size={16} />}
            <span>{savingProfile ? 'Saving...' : 'Save Health Profile'}</span>
          </button>
        </form>

        {/* Allergies Management */}
        <div className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h2 style={{ fontSize: '1.12rem' }}>Food Allergies</h2>

          <form onSubmit={handleAddAllergy} style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <input
              type="text"
              className="input"
              value={newAllergen}
              onChange={(e) => setNewAllergen(e.target.value)}
              placeholder="e.g. Peanuts, Milk, Gluten"
              style={{ flex: 1, minWidth: 160 }}
              aria-label="Allergen name"
            />
            <select
              className="select"
              value={newSeverity}
              onChange={(e) => setNewSeverity(e.target.value)}
              style={{ width: 130 }}
              aria-label="Allergy severity"
            >
              <option value="mild">Mild</option>
              <option value="moderate">Moderate</option>
              <option value="severe">Severe</option>
            </select>
            <button type="submit" className="btn btn-secondary" disabled={addingAllergy || !newAllergen.trim()}>
              {addingAllergy ? <Loader2 size={16} className="spinner" /> : <Plus size={16} />}
              <span>Add</span>
            </button>
          </form>

          {allergies.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              No allergies added yet.
            </p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {allergies.map((item) => (
                <div
                  key={item.id}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '10px 12px',
                    borderRadius: '10px',
                    border: '1px solid var(--border-light)',
                  }}
                >
                  <div>
                    <strong style={{ fontSize: '0.94rem' }}>{item.display_name}</strong>
                    <span
                      className={`badge ${
                        item.severity === 'severe'
                          ? 'badge-potential_risk'
                          : item.severity === 'moderate'
                            ? 'badge-needs_attention'
                            : 'badge-insufficient_data'
                      }`}
                      style={{ marginLeft: '10px', textTransform: 'capitalize' }}
                    >
                      {item.severity}
                    </span>
                  </div>
                  <button
                    type="button"
                    className="btn btn-danger"
                    onClick={() => handleDeleteAllergy(item.id)}
                    style={{ padding: '6px 10px' }}
                    aria-label={`Remove ${item.display_name}`}
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <DisclaimerBanner />
    </div>
  );
}
