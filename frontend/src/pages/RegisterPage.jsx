import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Leaf, Loader2, UserPlus } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { extractApiError } from '../services/apiClient';
import DisclaimerBanner from '../components/layout/DisclaimerBanner';

export default function RegisterPage() {
  const { register } = useAuth();
  const navigate = useNavigate();

  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await register({ full_name: fullName, email, password });
      navigate('/profile', { replace: true });
    } catch (err) {
      setError(extractApiError(err, 'Unable to register account.'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'grid',
        placeItems: 'center',
        padding: '24px',
      }}
    >
      <div style={{ width: '100%', maxWidth: 440, display: 'flex', flexDirection: 'column', gap: '18px' }}>
        <div style={{ textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '10px' }}>
          <div
            style={{
              width: 48,
              height: 48,
              borderRadius: 14,
              background: 'var(--green-900)',
              color: '#fff',
              display: 'grid',
              placeItems: 'center',
            }}
          >
            <Leaf size={24} />
          </div>
          <h1 style={{ fontSize: '1.65rem' }}>Create your account</h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.94rem' }}>
            Set up your allergies and health profile in seconds.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {error && <div className="alert alert-error">{error}</div>}

          <div>
            <label className="field-label" htmlFor="reg-name">
              Full Name
            </label>
            <input
              id="reg-name"
              type="text"
              className="input"
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              placeholder="Asha Rao"
              minLength={2}
              required
            />
          </div>

          <div>
            <label className="field-label" htmlFor="reg-email">
              Email Address
            </label>
            <input
              id="reg-email"
              type="email"
              className="input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="you@example.com"
              required
            />
          </div>

          <div>
            <label className="field-label" htmlFor="reg-password">
              Password (minimum 8 characters)
            </label>
            <input
              id="reg-password"
              type="password"
              className="input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Create a strong password"
              minLength={8}
              required
            />
          </div>

          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? <Loader2 size={17} className="spinner" /> : <UserPlus size={17} />}
            <span>{loading ? 'Creating account...' : 'Create Account'}</span>
          </button>

          <p style={{ textAlign: 'center', fontSize: '0.9rem', color: 'var(--text-secondary)' }}>
            Already have an account? <Link to="/login">Sign in</Link>
          </p>
        </form>

        <DisclaimerBanner />
      </div>
    </div>
  );
}
