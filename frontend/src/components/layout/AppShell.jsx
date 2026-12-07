import { NavLink, useNavigate } from 'react-router-dom';
import {
  History,
  LayoutDashboard,
  Leaf,
  LogOut,
  ScanBarcode,
  ShieldCheck,
  UserCheck,
} from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/scan', label: 'Scan & OCR', icon: ScanBarcode },
  { to: '/history', label: 'History', icon: History },
  { to: '/profile', label: 'Health Profile', icon: UserCheck },
];

export default function AppShell({ children }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              padding: '6px 10px 22px',
              borderBottom: '1px solid var(--border-light)',
              marginBottom: '18px',
            }}
          >
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: 10,
                background: 'var(--green-900)',
                color: '#fff',
                display: 'grid',
                placeItems: 'center',
              }}
            >
              <Leaf size={20} />
            </div>
            <div>
              <div style={{ fontWeight: 700, fontSize: '1.05rem', color: 'var(--green-900)' }}>
                SmartScan AI
              </div>
              <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                Scan Smart. Eat Better.
              </div>
            </div>
          </div>

          <nav style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
              >
                <Icon size={18} />
                <span>{label}</span>
              </NavLink>
            ))}
          </nav>
        </div>

        <div
          style={{
            borderTop: '1px solid var(--border-light)',
            paddingTop: '16px',
            display: 'flex',
            flexDirection: 'column',
            gap: '10px',
          }}
        >
          {user && (
            <div style={{ padding: '0 8px' }}>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  fontSize: '0.88rem',
                  fontWeight: 600,
                }}
              >
                <ShieldCheck size={15} color="var(--green-700)" />
                <span>{user.full_name}</span>
              </div>
              <div style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                {user.email}
              </div>
            </div>
          )}
          <button
            type="button"
            className="btn btn-outline"
            onClick={handleLogout}
            style={{ width: '100%', justifyContent: 'flex-start' }}
          >
            <LogOut size={16} />
            <span>Sign out</span>
          </button>
        </div>
      </aside>

      <main className="main-content">{children}</main>

      <nav className="mobile-nav" aria-label="Mobile Navigation">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}
            style={{
              flexDirection: 'column',
              gap: '3px',
              padding: '6px 10px',
              fontSize: '0.72rem',
            }}
          >
            <Icon size={18} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
