import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
  Link,
} from 'react-router-dom';
import Home from './pages/Home';
import Login from './pages/auth/Login';
import Register from './pages/auth/Register';
import Dashboard from './pages/Dashboard';
import BudgetOptimization from './pages/BudgetOptimization';
import Budgets from './pages/Budgets';
import Categories from './pages/Categories';
import Savings from './pages/Savings';
import Debts from './pages/Debts';
import FinancialHealth from './pages/FinancialHealth';
import Recommendations from './pages/Recommendations';
import Chatbot from './pages/Chatbot';
import Reports from './pages/Reports';
import Transactions from './pages/Transactions';
import ProtectedRoute from './components/auth/ProtectedRoute';
import MainLayout from './layouts/MainLayout';
import useAuth from './hooks/useAuth';

function NotFound() {
  return (
    <main className="page-container">
      <h1>Page not found</h1>
      <Link to="/dashboard">Return to dashboard</Link>
    </main>
  );
}

function AppRoutes() {
  const { isAuthenticated, isInitializing } = useAuth();

  if (isInitializing) {
    return (
      <div className="app-loading">
        <div className="app-spinner" />
        <p>Loading your account...</p>
      </div>
    );
  }

  return (
    <Routes>
      <Route
  path="/"
  element={
    isAuthenticated ? (
      <Navigate to="/dashboard" replace />
    ) : (
      <Home />
    )
  }
/>
      <Route
        path="/login"
        element={
          isAuthenticated ? <Navigate to="/dashboard" replace /> : <Login />
        }
      />

      <Route
        path="/register"
        element={
          isAuthenticated ? <Navigate to="/dashboard" replace /> : <Register />
        }
      />

      <Route element={<ProtectedRoute />}>
        <Route element={<MainLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/budget-optimization" element={<BudgetOptimization />} />
          <Route path="/budgets" element={<Budgets />} />
          <Route path="/categories" element={<Categories />} />
          <Route path="/transactions" element={<Transactions />} />
          <Route path="/savings" element={<Savings />} />
          <Route path="/debts" element={<Debts />} />
          <Route path="/financial-health" element={<FinancialHealth />} />
          <Route path="/recommendations" element={<Recommendations />} />
            <Route path="/chatbot" element={<Chatbot />} />
          <Route path="/reports" element={<Reports />} />
        </Route>
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppRoutes />
    </BrowserRouter>
  );
}
