import { NavLink } from 'react-router-dom';
import './Sidebar.css';

const navigation = [
  { label: 'Dashboard', path: '/dashboard', icon: '◫' },
  { label: 'Transactions', path: '/transactions', icon: '⇄' },
  { label: 'Budgets', path: '/budgets', icon: '▤' },
  { label: 'Budget Optimization', path: '/budget-optimization', icon: '✧' },
  { label: 'Savings', path: '/savings', icon: '◈' },
  { label: 'Debts', path: '/debts', icon: '◇' },
  { label: 'Financial Health', path: '/financial-health', icon: '♥' },
  { label: 'Recommendations', path: '/recommendations', icon: '✦' },
  { label: 'Reports', path: '/reports', icon: '▥' },
  { label: 'AI Advisor', path: '/chatbot', icon: '✧' },
];

export default function Sidebar() {
  return (
    <aside className="app-sidebar">
      <div className="sidebar-brand">
        <div className="sidebar-brand-icon">✦</div>
        <div>
          <strong>FinAdvisor</strong>
          <span>INTELLIGENT FINANCE</span>
        </div>
      </div>

      <p className="sidebar-section-label">WORKSPACE</p>

      <nav className="sidebar-navigation">
        {navigation.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              `sidebar-link${isActive ? ' active' : ''}`
            }
          >
            <span className="sidebar-link-icon">{item.icon}</span>
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span className="sidebar-status-dot" />
        <span>AI Finance Assistant</span>
      </div>
    </aside>
  );
}
