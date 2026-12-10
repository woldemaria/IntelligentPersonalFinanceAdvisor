import { useLocation } from 'react-router-dom';
import useAuth from '../../hooks/useAuth';
import './Navbar.css';

const pageTitles = {
  '/dashboard': 'Dashboard',
  '/transactions': 'Transactions',
  '/budgets': 'Budgets',
  '/savings': 'Savings Goals',
  '/debts': 'Debt Management',
  '/financial-health': 'Financial Health',
  '/recommendations': 'Recommendations',
  '/reports': 'Financial Reports',
  '/chatbot': 'AI Financial Advisor',
};

export default function Navbar() {
  const location = useLocation();
  const { user, logout } = useAuth();

  const pageTitle = pageTitles[location.pathname] || 'Finance Advisor';
  const initials = (user?.full_name || 'User')
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join('');

  return (
    <header className="app-navbar">
      <div className="navbar-page-title">
        <span>WORKSPACE</span>
        <h2>{pageTitle}</h2>
      </div>

      <div className="navbar-actions">
        <div className="navbar-user">
          <div className="navbar-avatar">{initials}</div>
          <div className="navbar-user-details">
            <strong>{user?.full_name || 'User'}</strong>
            <span>{user?.email || 'Account'}</span>
          </div>
        </div>

        <button
          type="button"
          className="navbar-logout"
          onClick={logout}
          aria-label="Sign out"
        >
          <span>↗</span>
          Sign out
        </button>
      </div>
    </header>
  );
}
