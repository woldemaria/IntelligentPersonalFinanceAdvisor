import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Activity,
  AlertCircle,
  ArrowDownRight,
  ArrowUpRight,
  CalendarDays,
  CheckCircle2,
  CreditCard,
  Download,
  PiggyBank,
  RefreshCw,
  Wallet,
} from 'lucide-react';
import {
  getFinancialSummary,
  getBudgetReport,
  getSavingsReport,
  getDebtReport,
  getRecurringReport,
} from '../services/reportService';
import { apiErrorMessage } from '../services/api';
import './Reports.css';

const money = (value, currency = 'ETB') =>
  new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency || 'ETB',
    maximumFractionDigits: 2,
  }).format(Number(value || 0));

const number = (value) =>
  new Intl.NumberFormat('en-US', { maximumFractionDigits: 1 }).format(
    Number(value || 0),
  );

const percent = (value) => `${number(value)}%`;

function MetricCard({ icon: Icon, label, value, detail, tone = 'blue' }) {
  return (
    <article className={`report-metric report-metric-${tone}`}>
      <div className="report-metric-top">
        <span>{label}</span>
        <span className="report-metric-icon"><Icon size={19} /></span>
      </div>
      <strong>{value}</strong>
      {detail && <small>{detail}</small>}
    </article>
  );
}

function ProgressBar({ value, tone = 'blue' }) {
  const safeValue = Math.max(0, Math.min(Number(value || 0), 100));
  return (
    <div className="report-progress-track">
      <div
        className={`report-progress-fill ${tone}`}
        style={{ width: `${safeValue}%` }}
      />
    </div>
  );
}

function Section({ title, subtitle, children, action }) {
  return (
    <section className="report-section">
      <div className="report-section-heading">
        <div>
          <h2>{title}</h2>
          {subtitle && <p>{subtitle}</p>}
        </div>
        {action}
      </div>
      {children}
    </section>
  );
}

export default function Reports() {
  const [summary, setSummary] = useState(null);
  const [budgets, setBudgets] = useState([]);
  const [savings, setSavings] = useState([]);
  const [debts, setDebts] = useState([]);
  const [recurring, setRecurring] = useState(null);
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState('');

  const loadReports = useCallback(async (showRefresh = false) => {
    if (showRefresh) setRefreshing(true);
    else setLoading(true);
    setError('');

    try {
      const params = {};
      if (startDate) params.start_date = startDate;
      if (endDate) params.end_date = endDate;

      const results = await Promise.allSettled([
        getFinancialSummary(params),
        getBudgetReport(),
        getSavingsReport(),
        getDebtReport(),
        getRecurringReport(),
      ]);

      const setters = [
        setSummary,
        setBudgets,
        setSavings,
        setDebts,
        setRecurring,
      ];
      const failures = [];

      results.forEach((result, index) => {
        if (result.status === 'fulfilled') {
          setters[index](result.value);
        } else {
          failures.push(result.reason);
        }
      });

      if (failures.length === results.length) {
        throw failures[0];
      }
      if (failures.length) {
        setError(
          'Some report sections could not be loaded. The available sections are still displayed.',
        );
      }
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, [startDate, endDate]);

  useEffect(() => {
    loadReports();
  }, [loadReports]);

  const totals = useMemo(() => ({
    budgeted: budgets.reduce((sum, item) => sum + Number(item.amount || 0), 0),
    budgetSpent: budgets.reduce((sum, item) => sum + Number(item.spent || 0), 0),
    savingsTarget: savings.reduce(
      (sum, item) => sum + Number(item.target_amount || 0), 0,
    ),
    savingsCurrent: savings.reduce(
      (sum, item) => sum + Number(item.current_amount || 0), 0,
    ),
    debtOutstanding: debts.reduce(
      (sum, item) => sum + Number(item.outstanding_balance || 0), 0,
    ),
  }), [budgets, savings, debts]);

  const transactionCount = Number(summary?.transaction_count || 0);
  const currency = summary?.currency || recurring?.currency || 'ETB';

  const exportSummary = () => {
    if (!summary) return;
    const rows = [
      ['Financial Report'],
      ['Start date', startDate || 'All time'],
      ['End date', endDate || 'All time'],
      ['Income', summary.total_income ?? 0],
      ['Expenses', summary.total_expenses ?? 0],
      ['Net balance', summary.net_balance ?? 0],
      ['Transactions', transactionCount],
    ];
    const csv = rows
      .map((row) => row.map((cell) => `"${String(cell).replaceAll('"', '""')}"`).join(','))
      .join('\n');
    const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8;' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'financial-report.csv';
    link.click();
    URL.revokeObjectURL(url);
  };

  if (loading) {
    return (
      <div className="reports-page">
        <div className="reports-loading">
          <span className="reports-spinner" />
          <p>Preparing your financial reports...</p>
        </div>
      </div>
    );
  }

  return (
    <main className="reports-page">
      <header className="reports-header">
        <div>
          <span className="reports-eyebrow">FINANCIAL INSIGHTS</span>
          <h1>Reports & Analytics</h1>
          <p>A clear picture of your income, spending, savings, and obligations.</p>
        </div>
        <div className="reports-header-actions">
          <button
            className="report-button secondary"
            onClick={() => loadReports(true)}
            disabled={refreshing}
          >
            <RefreshCw size={16} className={refreshing ? 'spin' : ''} />
            Refresh
          </button>
          <button
            className="report-button primary"
            onClick={exportSummary}
            disabled={!summary}
          >
            <Download size={16} />
            Export summary
          </button>
        </div>
      </header>

      <div className="reports-filter">
        <div className="reports-filter-label">
          <CalendarDays size={18} />
          <div>
            <strong>Reporting period</strong>
            <small>Filter income and expense summary by transaction date.</small>
          </div>
        </div>
        <label>
          <span>From</span>
          <input
            type="date"
            value={startDate}
            max={endDate || undefined}
            onChange={(event) => setStartDate(event.target.value)}
          />
        </label>
        <label>
          <span>To</span>
          <input
            type="date"
            value={endDate}
            min={startDate || undefined}
            onChange={(event) => setEndDate(event.target.value)}
          />
        </label>
        <button
          className="report-button secondary"
          onClick={() => { setStartDate(''); setEndDate(''); }}
        >
          Clear dates
        </button>
      </div>

      {error && (
        <div className="reports-alert">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <div className="reports-metrics">
        <MetricCard
          icon={ArrowUpRight}
          label="Total income"
          value={money(summary?.total_income, currency)}
          detail={`${transactionCount} transactions recorded`}
          tone="green"
        />
        <MetricCard
          icon={ArrowDownRight}
          label="Total expenses"
          value={money(summary?.total_expenses, currency)}
          detail="Recorded expenses in selected period"
          tone="rose"
        />
        <MetricCard
          icon={Wallet}
          label="Net balance"
          value={money(summary?.net_balance, currency)}
          detail="Income minus expenses"
          tone="blue"
        />
        <MetricCard
          icon={Activity}
          label="Transactions"
          value={number(transactionCount)}
          detail="Transactions in selected period"
          tone="violet"
        />
      </div>

      <div className="reports-two-column">
        <Section
          title="Budget utilization"
          subtitle="Actual spending compared with allocated budgets."
        >
          {budgets.length ? (
            <div className="report-list">
              {budgets.map((item) => (
                <div className="report-list-item" key={item.budget_id}>
                  <div className="report-item-heading">
                    <div>
                      <strong>{item.name}</strong>
                      <small>
                        {money(item.spent, currency)} spent of {money(item.amount, currency)}
                      </small>
                    </div>
                    <span className={item.is_over_budget ? 'report-status danger' : 'report-status'}>
                      {item.is_over_budget ? 'Over budget' : percent(item.utilization_percent)}
                    </span>
                  </div>
                  <ProgressBar
                    value={item.utilization_percent}
                    tone={item.is_over_budget ? 'rose' : 'blue'}
                  />
                  <small className="report-muted">
                    {money(item.remaining, currency)} remaining
                  </small>
                </div>
              ))}
              <div className="report-total-row">
                <span>Total budgeted</span>
                <strong>{money(totals.budgeted, currency)}</strong>
              </div>
            </div>
          ) : (
            <div className="report-empty">No budget report data available yet.</div>
          )}
        </Section>

        <Section
          title="Savings progress"
          subtitle="Progress toward your savings goals."
        >
          {savings.length ? (
            <div className="report-list">
              {savings.map((item) => (
                <div className="report-list-item" key={item.goal_id}>
                  <div className="report-item-heading">
                    <div>
                      <strong>{item.name}</strong>
                      <small>
                        {money(item.current_amount, currency)} of {money(item.target_amount, currency)}
                      </small>
                    </div>
                    <span className={item.is_completed ? 'report-status success' : 'report-status'}>
                      {item.is_completed ? 'Completed' : percent(item.progress_percent)}
                    </span>
                  </div>
                  <ProgressBar value={item.progress_percent} tone="green" />
                  <small className="report-muted">
                    {money(item.remaining_amount, currency)} remaining
                  </small>
                </div>
              ))}
              <div className="report-total-row">
                <span>Total saved</span>
                <strong>{money(totals.savingsCurrent, currency)}</strong>
              </div>
            </div>
          ) : (
            <div className="report-empty">No savings goals to report yet.</div>
          )}
        </Section>
      </div>

      <div className="reports-two-column">
        <Section
          title="Outstanding debts"
          subtitle="Current balances and interest rates."
        >
          {debts.length ? (
            <div className="report-list">
              {debts.map((item) => (
                <div className="report-list-item debt-item" key={item.debt_id}>
                  <div>
                    <strong>{item.name}</strong>
                    <small>Interest rate: {percent(item.interest_rate)}</small>
                  </div>
                  <strong>{money(item.outstanding_balance, currency)}</strong>
                </div>
              ))}
              <div className="report-total-row">
                <span>Total outstanding</span>
                <strong>{money(totals.debtOutstanding, currency)}</strong>
              </div>
            </div>
          ) : (
            <div className="report-empty">
              <CheckCircle2 size={20} />
              No outstanding debt records to display.
            </div>
          )}
        </Section>

        <Section
          title="Recurring projections"
          subtitle="Monthly-equivalent totals from active recurring schedules."
        >
          {recurring ? (
            <div className="recurring-report">
              <div className="recurring-highlight">
                <span>Projected monthly balance</span>
                <strong>{money(recurring.projected_monthly_balance, currency)}</strong>
              </div>
              <div className="recurring-stat">
                <span><ArrowUpRight size={16} /> Monthly recurring income</span>
                <strong>{money(recurring.monthly_recurring_income, currency)}</strong>
              </div>
              <div className="recurring-stat">
                <span><ArrowDownRight size={16} /> Monthly recurring expenses</span>
                <strong>{money(recurring.monthly_recurring_expenses, currency)}</strong>
              </div>
              <div className="recurring-counts">
                <span>{number(recurring.active_schedules)} active schedules</span>
                <span>{number(recurring.income_schedules)} income</span>
                <span>{number(recurring.expense_schedules)} expenses</span>
              </div>
              <small className="report-muted">
                These are monthly-equivalent projections, not transactions already recorded.
              </small>
            </div>
          ) : (
            <div className="report-empty">Recurring projections are unavailable.</div>
          )}
        </Section>
      </div>

      <footer className="reports-footer">
        <div>
          <PiggyBank size={17} />
          <span>Reports are generated from your account's recorded financial data.</span>
        </div>
        <span><CreditCard size={15} /> {currency}</span>
      </footer>
    </main>
  );
}
