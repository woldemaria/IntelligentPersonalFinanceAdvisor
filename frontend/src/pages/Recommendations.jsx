import { useCallback, useEffect, useState } from 'react';
import {
  Activity,
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  TrendingUp,
  Wallet,
  PiggyBank,
  CreditCard,
  Target,
  Lightbulb,
} from 'lucide-react';

import financialRecommendationService from '../services/financialRecommendationService';
import { apiErrorMessage } from '../services/api';

const priorityColors = {
  critical: '#ef4444',
  high: '#f97316',
  medium: '#eab308',
  low: '#10b981',
};

const formatMoney = (value, currency = 'ETB') => {
  if (value === null || value === undefined) return '—';

  const number = Number(value);
  if (!Number.isFinite(number)) return '—';

  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: 2,
  }).format(number);
};

const formatNumber = (value) => {
  if (value === null || value === undefined) return '—';
  const number = Number(value);
  return Number.isFinite(number) ? number.toLocaleString() : value;
};

const formatPercent = (value) => {
  if (value === null || value === undefined) return '—';

  const number = Number(value);
  if (!Number.isFinite(number)) return '—';

  // Backend monthly savings rate may be returned as a ratio.
  return `${(number <= 1 && number >= -1 ? number * 100 : number).toFixed(1)}%`;
};

const formatCategory = (value) =>
  String(value || 'General')
    .replace(/[_-]/g, ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

const priorityLabel = (priority) =>
  String(priority || 'medium').toUpperCase();

const styles = `
  .recommendations-page {
    --rec-text: var(--text-primary, #e5edf8);
    --rec-muted: var(--text-secondary, #94a3b8);
    --rec-card: var(--card-bg, #111c2e);
    --rec-border: var(--border-color, rgba(148,163,184,.16));
    color: var(--rec-text);
    max-width: 1500px;
    width: 100%;
    margin: 0 auto;
    padding: 28px;
  }
  .rec-header {
    display:flex;
    justify-content:space-between;
    align-items:flex-start;
    gap:20px;
    margin-bottom:25px;
  }
  .rec-eyebrow {
    color:#34d399;
    font-size:12px;
    font-weight:800;
    letter-spacing:.13em;
    text-transform:uppercase;
    margin-bottom:9px;
  }
  .rec-header h1 {
    font-size:clamp(25px,4vw,34px);
    letter-spacing:-.04em;
    margin:0;
  }
  .rec-header p {
    color:var(--rec-muted);
    margin:9px 0 0;
    line-height:1.6;
  }
  .rec-refresh {
    display:flex;
    align-items:center;
    gap:8px;
    padding:11px 15px;
    border:1px solid var(--rec-border);
    border-radius:12px;
    background:var(--rec-card);
    color:var(--rec-text);
    font-weight:700;
    cursor:pointer;
    white-space:nowrap;
  }
  .rec-refresh:disabled { opacity:.6; cursor:wait; }
  .rec-section-title {
    font-size:17px;
    font-weight:800;
    margin:0 0 15px;
    display:flex;
    align-items:center;
    gap:9px;
  }
  .rec-section-title svg { color:#34d399; }
  .rec-grid {
    display:grid;
    grid-template-columns:repeat(4,minmax(0,1fr));
    gap:14px;
    margin-bottom:25px;
  }
  .rec-metric {
    min-width:0;
    background:var(--rec-card);
    border:1px solid var(--rec-border);
    border-radius:16px;
    padding:18px;
  }
  .rec-metric-top {
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:8px;
    margin-bottom:15px;
  }
  .rec-metric-icon {
    width:38px;
    height:38px;
    border-radius:12px;
    display:grid;
    place-items:center;
    color:#34d399;
    background:rgba(16,185,129,.12);
  }
  .rec-metric-label {
    color:var(--rec-muted);
    font-size:12px;
    font-weight:600;
  }
  .rec-metric-value {
    font-size:clamp(17px,2vw,23px);
    font-weight:800;
    letter-spacing:-.035em;
    overflow-wrap:anywhere;
  }
  .rec-panel {
    background:var(--rec-card);
    border:1px solid var(--rec-border);
    border-radius:18px;
    padding:21px;
    min-width:0;
  }
  .rec-two-col {
    display:grid;
    grid-template-columns:minmax(0,1fr) minmax(0,1fr);
    gap:18px;
    margin-bottom:24px;
  }
  .rec-risk-summary {
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:15px;
    padding:15px;
    border-radius:13px;
    background:rgba(148,163,184,.06);
    margin-bottom:15px;
  }
  .rec-risk-summary strong {
    display:block;
    font-size:22px;
    margin-bottom:4px;
  }
  .rec-risk-summary span {
    color:var(--rec-muted);
    font-size:12px;
  }
  .rec-priority {
    display:inline-flex;
    align-items:center;
    border-radius:30px;
    padding:5px 10px;
    font-size:10px;
    font-weight:900;
    letter-spacing:.06em;
    white-space:nowrap;
  }
  .rec-risk-item {
    border:1px solid var(--rec-border);
    border-left:3px solid var(--risk-color);
    border-radius:12px;
    padding:13px;
    margin-top:10px;
  }
  .rec-risk-item h3 {
    font-size:14px;
    margin:0 0 7px;
  }
  .rec-risk-item p {
    color:var(--rec-muted);
    font-size:12px;
    line-height:1.6;
    margin:0;
  }
  .rec-filter-row {
    display:flex;
    gap:10px;
    flex-wrap:wrap;
    margin-bottom:17px;
  }
  .rec-filter {
    min-width:145px;
    border:1px solid var(--rec-border);
    background:var(--rec-card);
    color:var(--rec-text);
    border-radius:10px;
    padding:10px 12px;
    font-size:13px;
    outline:none;
  }
  .rec-list {
    display:grid;
    grid-template-columns:repeat(2,minmax(0,1fr));
    gap:14px;
  }
  .rec-item {
    border:1px solid var(--rec-border);
    border-radius:15px;
    padding:17px;
    min-width:0;
  }
  .rec-item-top {
    display:flex;
    align-items:center;
    justify-content:space-between;
    flex-wrap:wrap;
    gap:9px;
    margin-bottom:12px;
  }
  .rec-category {
    color:#34d399;
    font-size:11px;
    font-weight:800;
    text-transform:uppercase;
    letter-spacing:.07em;
  }
  .rec-item h3 {
    font-size:15px;
    margin:0 0 9px;
    line-height:1.5;
  }
  .rec-item p {
    color:var(--rec-muted);
    font-size:12px;
    line-height:1.7;
    margin:0;
    overflow-wrap:anywhere;
  }
  .rec-action {
    display:flex;
    align-items:flex-start;
    gap:9px;
    padding:12px;
    margin-top:14px;
    border-radius:11px;
    background:rgba(16,185,129,.08);
    color:var(--rec-text);
    font-size:12px;
    line-height:1.6;
  }
  .rec-action svg { color:#34d399; flex-shrink:0; margin-top:1px; }
  .rec-guidance {
    margin-top:11px;
    padding-top:11px;
    border-top:1px solid var(--rec-border);
    color:var(--rec-muted);
    font-size:12px;
    line-height:1.7;
  }
  .rec-monthly-grid {
    display:grid;
    grid-template-columns:repeat(3,minmax(0,1fr));
    gap:11px;
  }
  .rec-monthly-item {
    border:1px solid var(--rec-border);
    border-radius:12px;
    padding:13px;
  }
  .rec-monthly-item span {
    display:block;
    color:var(--rec-muted);
    font-size:11px;
    margin-bottom:7px;
  }
  .rec-monthly-item strong { font-size:16px; overflow-wrap:anywhere; }
  .rec-actions {
    display:grid;
    grid-template-columns:repeat(2,minmax(0,1fr));
    gap:10px;
  }
  .rec-suggested-action {
    display:flex;
    align-items:flex-start;
    gap:10px;
    border:1px solid var(--rec-border);
    border-radius:12px;
    padding:13px;
    font-size:12px;
    line-height:1.6;
  }
  .rec-suggested-action svg { color:#34d399; flex-shrink:0; }
  .rec-empty {
    color:var(--rec-muted);
    text-align:center;
    padding:25px 12px;
    font-size:13px;
    line-height:1.6;
  }
  .rec-error {
    display:flex;
    gap:10px;
    align-items:center;
    padding:14px;
    margin-bottom:18px;
    border-radius:12px;
    border:1px solid rgba(239,68,68,.3);
    color:#fca5a5;
    background:rgba(239,68,68,.08);
  }
  .rec-loading {
    min-height:230px;
    display:grid;
    place-items:center;
    color:var(--rec-muted);
  }
  .rec-loading svg { animation:rec-spin 1s linear infinite; }
  @keyframes rec-spin { to { transform:rotate(360deg); } }
  @media(max-width:1050px) {
    .rec-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
  }
  @media(max-width:800px) {
    .rec-two-col { grid-template-columns:1fr; }
    .rec-list { grid-template-columns:1fr; }
  }
  @media(max-width:600px) {
    .recommendations-page { padding:18px 14px; }
    .rec-header { flex-direction:column; }
    .rec-grid { gap:10px; }
    .rec-panel { padding:16px; }
    .rec-monthly-grid { grid-template-columns:repeat(2,minmax(0,1fr)); }
    .rec-actions { grid-template-columns:1fr; }
  }
`;

export default function Recommendations() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [category, setCategory] = useState('');
  const [priority, setPriority] = useState('');

  const loadRecommendations = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const params = {};
      if (category) params.category = category;
      if (priority) params.priority = priority;

      const result =
        await financialRecommendationService.getFinancialRecommendations(params);

      setData(result);
    } catch (err) {
      setError(
        apiErrorMessage(err, 'Unable to load financial recommendations.')
      );
    } finally {
      setLoading(false);
    }
  }, [category, priority]);

  useEffect(() => {
    loadRecommendations();
  }, [loadRecommendations]);

  const snapshot = data?.financial_snapshot ?? {};
  const riskAssessment = data?.risk_assessment ?? {};
  const monthly = data?.monthly_metrics ?? {};
  const recommendations = data?.recommendations ?? [];
  const risks = riskAssessment.risks ?? [];
  const suggestedActions = data?.suggested_actions ?? [];

  const currency = 'ETB';

  const metricCards = [
    {
      label: 'Total Income',
      value: formatMoney(snapshot.total_income, currency),
      icon: TrendingUp,
    },
    {
      label: 'Total Expenses',
      value: formatMoney(snapshot.total_expenses, currency),
      icon: Wallet,
    },
    {
      label: 'Total Savings',
      value: formatMoney(snapshot.total_saved, currency),
      icon: PiggyBank,
    },
    {
      label: 'Outstanding Debt',
      value: formatMoney(snapshot.total_outstanding_debt, currency),
      icon: CreditCard,
    },
  ];

  const monthlyCards = [
    ['Monthly Income', formatMoney(monthly.monthly_income, currency)],
    ['Monthly Expenses', formatMoney(monthly.monthly_expenses, currency)],
    ['Monthly Balance', formatMoney(monthly.monthly_balance, currency)],
    ['Savings Rate', formatPercent(monthly.monthly_savings_rate)],
    ['Transactions', formatNumber(monthly.monthly_transaction_count)],
    ['Reference Month', monthly.reference_month ?? '—'],
  ];

  return (
    <main className="recommendations-page">
      <style>{styles}</style>

      <header className="rec-header">
        <div>
          <div className="rec-eyebrow">AI Financial Intelligence</div>
          <h1>Financial Recommendations</h1>
          <p>
            Personalized insights and actionable guidance generated from your
            recorded financial information.
          </p>
        </div>

        <button
          className="rec-refresh"
          onClick={loadRecommendations}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      {error && (
        <div className="rec-error" role="alert">
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      {loading ? (
        <div className="rec-loading">
          <div>
            <RefreshCw size={25} />
            <p>Analyzing your financial information...</p>
          </div>
        </div>
      ) : data ? (
        <>
          <h2 className="rec-section-title">
            <Wallet size={19} />
            Financial Snapshot
          </h2>

          <section className="rec-grid">
            {metricCards.map((metric) => {
              const Icon = metric.icon;

              return (
                <article className="rec-metric" key={metric.label}>
                  <div className="rec-metric-top">
                    <span className="rec-metric-label">{metric.label}</span>
                    <span className="rec-metric-icon">
                      <Icon size={19} />
                    </span>
                  </div>
                  <strong className="rec-metric-value">{metric.value}</strong>
                </article>
              );
            })}
          </section>

          <section className="rec-two-col">
            <article className="rec-panel">
              <h2 className="rec-section-title">
                <ShieldAlert size={19} />
                Risk Assessment
              </h2>

              <div className="rec-risk-summary">
                <div>
                  <strong>{riskAssessment.total_risks ?? risks.length}</strong>
                  <span>Identified financial risks</span>
                </div>

                <span
                  className="rec-priority"
                  style={{
                    color: priorityColors[riskAssessment.risk_level] ?? '#94a3b8',
                    background: `${priorityColors[riskAssessment.risk_level] ?? '#94a3b8'}18`,
                  }}
                >
                  {priorityLabel(riskAssessment.risk_level)}
                </span>
              </div>

              {risks.length ? (
                risks.map((risk, index) => (
                  <div
                    className="rec-risk-item"
                    key={`${risk.category}-${risk.title}-${index}`}
                    style={{
                      '--risk-color': priorityColors[risk.priority] ?? '#64748b',
                    }}
                  >
                    <div className="rec-item-top">
                      <span className="rec-category">
                        {formatCategory(risk.category)}
                      </span>
                      <span
                        className="rec-priority"
                        style={{
                          color: priorityColors[risk.priority],
                          background: `${priorityColors[risk.priority]}18`,
                        }}
                      >
                        {priorityLabel(risk.priority)}
                      </span>
                    </div>
                    <h3>{risk.title}</h3>
                    <p>{risk.description}</p>
                  </div>
                ))
              ) : (
                <div className="rec-empty">
                  {riskAssessment.has_financial_risks === false
                    ? 'No financial risks were identified in this assessment.'
                    : 'No risk details were returned.'}
                </div>
              )}
            </article>

            <article className="rec-panel">
              <h2 className="rec-section-title">
                <Activity size={19} />
                Monthly Financial Metrics
              </h2>

              <div className="rec-monthly-grid">
                {monthlyCards.map(([label, value]) => (
                  <div className="rec-monthly-item" key={label}>
                    <span>{label}</span>
                    <strong>{value}</strong>
                  </div>
                ))}
              </div>

              <div className="rec-guidance">
                Reporting period: {data.reporting_period ?? '—'}
                <br />
                Monthly transactions: {monthly.has_monthly_transactions ? 'Available' : 'Not available'}
                <br />
                Financial profile: {monthly.has_financial_profile ? 'Available' : 'Not available'}
              </div>
            </article>
          </section>

          <section className="rec-panel" style={{ marginBottom: 24 }}>
            <h2 className="rec-section-title">
              <Sparkles size={19} />
              Personalized Recommendations
              <span style={{ color: 'var(--rec-muted)', fontSize: 12 }}>
                ({data.total_recommendations ?? recommendations.length})
              </span>
            </h2>

            <div className="rec-filter-row">
              <select
                className="rec-filter"
                value={category}
                onChange={(event) => setCategory(event.target.value)}
                aria-label="Filter recommendations by category"
              >
                <option value="">All categories</option>
                <option value="savings">Savings</option>
                <option value="debt">Debt</option>
                <option value="budget">Budget</option>
                <option value="income">Income</option>
                <option value="expenses">Expenses</option>
              </select>

              <select
                className="rec-filter"
                value={priority}
                onChange={(event) => setPriority(event.target.value)}
                aria-label="Filter recommendations by priority"
              >
                <option value="">All priorities</option>
                <option value="critical">Critical</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
            </div>

            {recommendations.length ? (
              <div className="rec-list">
                {recommendations.map((item, index) => (
                  <article
                    className="rec-item"
                    key={`${item.category}-${item.title}-${index}`}
                  >
                    <div className="rec-item-top">
                      <span className="rec-category">
                        {formatCategory(item.category)}
                      </span>
                      <span
                        className="rec-priority"
                        style={{
                          color: priorityColors[item.priority] ?? '#94a3b8',
                          background: `${priorityColors[item.priority] ?? '#94a3b8'}18`,
                        }}
                      >
                        {priorityLabel(item.priority)}
                      </span>
                    </div>

                    <h3>{item.title}</h3>
                    <p>{item.description}</p>

                    {item.recommended_action && (
                      <div className="rec-action">
                        <ArrowRight size={16} />
                        <span>
                          <strong>Recommended action:</strong>{' '}
                          {item.recommended_action}
                        </span>
                      </div>
                    )}

                    {item.supporting_guidance && (
                      <div className="rec-guidance">
                        <strong>Financial guidance:</strong>{' '}
                        {typeof item.supporting_guidance === 'string'
                          ? item.supporting_guidance
                          : JSON.stringify(item.supporting_guidance)}
                      </div>
                    )}

                    {item.rule && (
                      <div className="rec-guidance">
                        <strong>Reason:</strong> {item.rule}
                      </div>
                    )}
                  </article>
                ))}
              </div>
            ) : (
              <div className="rec-empty">
                No recommendations match the selected filters.
              </div>
            )}
          </section>

          <section className="rec-panel">
            <h2 className="rec-section-title">
              <Lightbulb size={19} />
              Suggested Actions
            </h2>

            {suggestedActions.length ? (
              <div className="rec-actions">
                {suggestedActions.map((item, index) => (
                  <div className="rec-suggested-action" key={`${item.category}-${index}`}>
                    <CheckCircle2 size={18} />
                    <span>
                      <strong>{formatCategory(item.category)}:</strong>{' '}
                      {item.action}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="rec-empty">
                No suggested actions were returned.
              </div>
            )}
          </section>
        </>
      ) : (
        <div className="rec-panel rec-empty">
          No recommendation data is available.
        </div>
      )}
    </main>
  );
}
