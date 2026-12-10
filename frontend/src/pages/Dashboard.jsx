import { useState } from 'react';
import useDashboard from '../hooks/useDashboard';
import {
  formatCurrency,
  formatNumber,
  formatPercentage,
} from '../utils/formatCurrency';
import './Dashboard.css';

function MetricCard({ title, value, description }) {
  return (
    <article className="dashboard-metric-card">
      <p className="dashboard-card-label">{title}</p>
      <h3>{value}</h3>
      <p className="dashboard-card-description">{description}</p>
    </article>
  );
}

function ProgressCard({ title, amount, total, percentage }) {
  const progress = Math.min(
    Math.max(Number(percentage) || 0, 0),
    100
  );

  return (
    <article className="dashboard-panel">
      <div className="dashboard-panel-heading">
        <h3>{title}</h3>
        <strong>{formatPercentage(percentage)}</strong>
      </div>
      <div className="dashboard-progress-track">
        <div
          className="dashboard-progress-fill"
          style={{ width: `${progress}%` }}
        />
      </div>
      <div className="dashboard-progress-values">
        <span>{formatCurrency(amount)}</span>
        <span>Target: {formatCurrency(total)}</span>
      </div>
    </article>
  );
}

export default function Dashboard() {
  const [reportingDate, setReportingDate] = useState('');
  const {
    dashboard,
    isLoading,
    error,
    refreshDashboard,
  } = useDashboard(reportingDate);

  if (isLoading && !dashboard) {
    return (
      <main className="dashboard-page">
        <div className="dashboard-loading">
          <div className="dashboard-spinner" />
          <p>Loading your financial overview...</p>
        </div>
      </main>
    );
  }

  if (error && !dashboard) {
    return (
      <main className="dashboard-page">
        <section className="dashboard-error">
          <h2>Unable to load dashboard</h2>
          <p>{error}</p>
          <button onClick={refreshDashboard}>Try again</button>
        </section>
      </main>
    );
  }

  if (!dashboard) return null;

  const financial = dashboard.financial_summary;
  const budget = dashboard.budget_summary;
  const savings = dashboard.savings_summary;
  const debt = dashboard.debt_summary;
  const transactions = dashboard.transaction_summary;
  const health = dashboard.financial_health;

  return (
    <main className="dashboard-page">
      <header className="dashboard-header">
        <div>
          <p className="dashboard-eyebrow">FINANCIAL OVERVIEW</p>
          <h1>Dashboard</h1>
          <p className="dashboard-subtitle">
            Understand your money and make smarter financial decisions.
          </p>
        </div>

        <div className="dashboard-date-control">
          <label htmlFor="dashboard-reporting-date">
            Reporting date
          </label>
          <input
            id="dashboard-reporting-date"
            type="date"
            value={reportingDate}
            onChange={(event) => setReportingDate(event.target.value)}
          />
        </div>
      </header>

      {error && (
        <div className="dashboard-inline-error">
          {error}
          <button onClick={refreshDashboard}>Retry</button>
        </div>
      )}

      <section className="dashboard-welcome">
        <div>
          <p>Your reporting period</p>
          <h2>{dashboard.reporting_period}</h2>
          <span>Reporting date: {dashboard.reporting_date}</span>
        </div>
        <div className="dashboard-welcome-icon">✦</div>
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <p className="dashboard-eyebrow">YOUR MONEY</p>
            <h2>Financial summary</h2>
          </div>
        </div>

        <div className="dashboard-metrics-grid">
          <MetricCard
            title="Monthly income"
            value={formatCurrency(financial.monthly_income)}
            description="Income this reporting month"
          />
          <MetricCard
            title="Monthly expenses"
            value={formatCurrency(financial.monthly_expenses)}
            description="Expenses this reporting month"
          />
          <MetricCard
            title="Monthly balance"
            value={formatCurrency(financial.monthly_balance)}
            description="Income minus expenses"
          />
          <MetricCard
            title="Total savings"
            value={formatCurrency(financial.total_savings)}
            description={`Savings rate: ${formatPercentage(financial.savings_rate)}`}
          />
        </div>
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <p className="dashboard-eyebrow">PLAN AND PROGRESS</p>
            <h2>Budgets and savings</h2>
          </div>
        </div>

        <div className="dashboard-two-column">
          <div className="dashboard-panel">
            <h3>Budget overview</h3>
            <div className="dashboard-large-value">
              {formatCurrency(budget.total_spent)}
            </div>
            <p className="dashboard-muted">
              Spent of {formatCurrency(budget.total_budget)}
            </p>
            <div className="dashboard-progress-track">
              <div
                className="dashboard-progress-fill"
                style={{
                  width: `${Math.min(Number(budget.utilization_percentage) || 0, 100)}%`,
                }}
              />
            </div>
            <div className="dashboard-stat-list">
              <div>
                <span>Remaining budget</span>
                <strong>{formatCurrency(budget.remaining_budget)}</strong>
              </div>
              <div>
                <span>Active budgets</span>
                <strong>{formatNumber(budget.active_budgets, 0)}</strong>
              </div>
              <div>
                <span>Exceeded budgets</span>
                <strong>{formatNumber(budget.exceeded_budgets, 0)}</strong>
              </div>
            </div>
          </div>

          <ProgressCard
            title="Savings goals"
            amount={savings.total_saved_amount}
            total={savings.total_target_amount}
            percentage={savings.completion_percentage}
          />
        </div>

        <div className="dashboard-panel dashboard-savings-details">
          <div>
            <span>Total savings goals</span>
            <strong>{formatNumber(savings.total_goals, 0)}</strong>
          </div>
          <div>
            <span>Remaining to target</span>
            <strong>{formatCurrency(savings.remaining_amount)}</strong>
          </div>
        </div>
      </section>

      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <p className="dashboard-eyebrow">FINANCIAL OBLIGATIONS</p>
            <h2>Debt overview</h2>
          </div>
        </div>

        <div className="dashboard-metrics-grid dashboard-three-column">
          <MetricCard
            title="Total debts"
            value={formatNumber(debt.total_debts, 0)}
            description="Recorded debt accounts"
          />
          <MetricCard
            title="Outstanding debt"
            value={formatCurrency(debt.total_outstanding)}
            description="Amount remaining to pay"
          />
          <MetricCard
            title="Total paid"
            value={formatCurrency(debt.total_paid)}
            description="Amount already paid"
          />
        </div>
      </section>
      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <p className="dashboard-eyebrow">ACTIVITY</p>
            <h2>Transaction summary</h2>
          </div>
        </div>

        <div className="dashboard-metrics-grid dashboard-three-column">
          <MetricCard
            title="Total transactions"
            value={formatNumber(transactions.total_transactions, 0)}
            description="Transactions this month"
          />
          <MetricCard
            title="Income transactions"
            value={formatNumber(transactions.income_transactions, 0)}
            description="Recorded income entries"
          />
          <MetricCard
            title="Expense transactions"
            value={formatNumber(transactions.expense_transactions, 0)}
            description="Recorded expense entries"
          />
        </div>
      </section>
      <section className="dashboard-section">
        <div className="dashboard-section-heading">
          <div>
            <p className="dashboard-eyebrow">AI FINANCIAL INSIGHTS</p>
            <h2>Financial health</h2>
          </div>
        </div>

        <div className="dashboard-health-panel">
          <div className="dashboard-health-score">
            <span>Health score</span>
            <strong>{formatNumber(health.score, 0)}<small>/100</small></strong>
            <span className="dashboard-health-status">{health.status}</span>
          </div>

          <div className="dashboard-health-details">
            <h3>Your financial health at a glance</h3>
            <p>
              Your financial health score summarizes your current financial
              position.
            </p>
            <div className="dashboard-stat-list">
              <div>
                <span>Available recommendations</span>
                <strong>{formatNumber(health.recommendations_count, 0)}</strong>
              </div>
            </div>
          </div>
        </div>
      </section>
      <footer className="dashboard-footer">
        <span>Intelligent Finance Advisor</span>
        <span>Your financial future, made clearer.</span>
      </footer>
    </main>
  );
}
