import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import AppShell from './components/layout/AppShell';
import ProtectedRoute from './components/layout/ProtectedRoute';
import DashboardPage from './pages/DashboardPage';
import HealthProfilePage from './pages/HealthProfilePage';
import HistoryPage from './pages/HistoryPage';
import LoginPage from './pages/LoginPage';
import ProductReportPage from './pages/ProductReportPage';
import RegisterPage from './pages/RegisterPage';
import ScanPage from './pages/ScanPage';

function ProtectedPage({ children }) {
  return (
    <ProtectedRoute>
      <AppShell>{children}</AppShell>
    </ProtectedRoute>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route
            path="/dashboard"
            element={
              <ProtectedPage>
                <DashboardPage />
              </ProtectedPage>
            }
          />
          <Route
            path="/scan"
            element={
              <ProtectedPage>
                <ScanPage />
              </ProtectedPage>
            }
          />
          <Route
            path="/report/:scanId"
            element={
              <ProtectedPage>
                <ProductReportPage />
              </ProtectedPage>
            }
          />
          <Route
            path="/history"
            element={
              <ProtectedPage>
                <HistoryPage />
              </ProtectedPage>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedPage>
                <HealthProfilePage />
              </ProtectedPage>
            }
          />

          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
