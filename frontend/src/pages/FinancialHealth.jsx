import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Activity,
  AlertCircle,
  ArrowUpRight,
  CheckCircle2,
  HeartPulse,
  Info,
  RefreshCw,
  ShieldCheck,
  Sparkles,
  TrendingUp,
} from 'lucide-react';

import financialHealthService from '../services/financialHealthService';
import { apiErrorMessage } from '../services/api';

const formatLabel = (value) =>
  String(value)
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/[_-]/g, ' ')
    .replace(/\b\w/g, (letter) => letter.toUpperCase());

const formatValue = (value) => {
  if (value === null || value === undefined) return '—';
  if (typeof value === 'boolean') return value ? 'Yes' : 'No';
  if (typeof value === 'number') return value.toLocaleString();
  if (typeof value === 'string') return value;
  return JSON.stringify(value);
};

const findScore = (data) => {
  if (typeof data === 'number') return data;
  if (!data || typeof data !== 'object') return null;

  const keys = ['score', 'health_score', 'financial_health_score', 'overall_score'];

  for (const key of keys) {
    const value = Number(data[key]);
    if (data[key] !== undefined && data[key] !== null && Number.isFinite(value)) {
      return value;
    }
  }

  return null;
};

const getScoreStatus = (score) => {
  if (score === null) {
    return {
      label: 'Score unavailable',
      description: 'Your financial health score has not been provided.',
      color: '#64748b',
    };
  }

  if (score >= 80) {
    return {
      label: 'Excellent',
      description: 'Your financial position is looking strong.',
      color: '#10b981',
    };
  }

  if (score >= 60) {
    return {
      label: 'Good',
      description: 'You have a good foundation. Keep improving your financial habits.',
      color: '#0ea5e9',
    };
  }

  if (score >= 40) {
    return {
      label: 'Fair',
      description: 'There are opportunities to strengthen your financial position.',
      color: '#f59e0b',
    };
  }

  return {
    label: 'Needs attention',
    description: 'Focus on improving your financial stability one step at a time.',
    color: '#ef4444',
  };
};

const styles = `
  .financial-health-page {
    --fh-text: var(--text-primary, #e5edf8);
    --fh-muted: var(--text-secondary, #94a3b8);
    --fh-card: var(--card-bg, #111c2e);
    --fh-border: var(--border-color, rgba(148,163,184,.16));
    color: var(--fh-text);
    width: 100%;
    max-width: 1440px;
    margin: 0 auto;
    padding: 28px;
  }
  .fh-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 18px;
    margin-bottom: 28px;
  }
  .fh-eyebrow {
    color: #34d399;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: .13em;
    text-transform: uppercase;
    margin-bottom: 9px;
  }
  .fh-header h1 {
    margin: 0;
    font-size: clamp(25px, 4vw, 34px);
    letter-spacing: -.04em;
  }
  .fh-header p {
    color: var(--fh-muted);
    margin: 9px 0 0;
    line-height: 1.6;
  }
  .fh-refresh {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    border: 1px solid var(--fh-border);
    background: var(--fh-card);
    color: var(--fh-text);
    padding: 11px 15px;
    border-radius: 12px;
    font-weight: 700;
    cursor: pointer;
  }
  .fh-refresh:disabled { opacity: .6; cursor: wait; }
  .fh-grid {
    display: grid;
    grid-template-columns: minmax(280px, .85fr) minmax(0, 1.5fr);
    gap: 20px;
  }
  .fh-card {
    background: var(--fh-card);
    border: 1px solid var(--fh-border);
    border-radius: 20px;
    padding: 23px;
    min-width: 0;
  }
  .fh-score-card {
    background:
      radial-gradient(circle at 85% 10%, rgba(16,185,129,.16), transparent 38%),
      var(--fh-card);
  }
  .fh-card-heading {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 15px;
    font-weight: 800;
    margin-bottom: 22px;
  }
  .fh-icon {
    display: grid;
    place-items: center;
    width: 38px;
    height: 38px;
    border-radius: 12px;
    color: #34d399;
    background: rgba(16,185,129,.12);
  }
  .fh-score-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 12px 0 20px;
  }
  .fh-score-ring {
    width: 190px;
    height: 190px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    position: relative;
    background: conic-gradient(var(--score-color) var(--score-progress), rgba(148,163,184,.15) 0);
  }
  .fh-score-ring::before {
    content: '';
    position: absolute;
    inset: 11px;
    border-radius: 50%;
    background: var(--fh-card);
    border: 1px solid var(--fh-border);
  }
  .fh-score-number {
    position: relative;
    z-index: 1;
    text-align: center;
  }
  .fh-score-number strong {
    display: block;
    font-size: 48px;
    line-height: 1.1;
    letter-spacing: -.06em;
  }
  .fh-score-number span {
    color: var(--fh-muted);
    font-size: 12px;
    font-weight: 700;
  }
  .fh-status {
    margin-top: 19px;
    font-size: 20px;
    font-weight: 800;
  }
  .fh-description {
    text-align: center;
    color: var(--fh-muted);
    font-size: 13px;
    line-height: 1.6;
    max-width: 290px;
    margin: 8px auto 0;
  }
  .fh-info {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 14px;
    margin-top: 20px;
    border-radius: 13px;
    background: rgba(59,130,246,.08);
    color: var(--fh-muted);
    font-size: 12px;
    line-height: 1.6;
  }
  .fh-details {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }
  .fh-detail {
    border: 1px solid var(--fh-border);
    border-radius: 14px;
    padding: 16px;
    min-width: 0;
  }
  .fh-detail-label {
    display: block;
    color: var(--fh-muted);
    font-size: 12px;
    margin-bottom: 9px;
    overflow-wrap: anywhere;
  }
  .fh-detail-value {
    display: block;
    font-size: 17px;
    font-weight: 800;
    overflow-wrap: anywhere;
  }
  .fh-data-section { margin-top: 20px; }
  .fh-data-section h2 {
    font-size: 17px;
    margin: 0 0 15px;
  }
  .fh-list {
    display: grid;
    gap: 10px;
  }
  .fh-list-item {
    display: flex;
    gap: 10px;
    align-items: flex-start;
    padding: 13px;
    border: 1px solid var(--fh-border);
    border-radius: 12px;
    color: var(--fh-muted);
    font-size: 13px;
    line-height: 1.6;
    overflow-wrap: anywhere;
  }
  .fh-list-item svg { color: #34d399; flex-shrink: 0; margin-top: 2px; }
  .fh-error {
    padding: 16px;
    margin-bottom: 20px;
    border: 1px solid rgba(239,68,68,.3);
    border-radius: 13px;
    color: #fca5a5;
    background: rgba(239,68,68,.08);
    display: flex;
    gap: 10px;
    align-items: center;
  }
  .fh-empty {
    color: var(--fh-muted);
    text-align: center;
    padding: 28px 12px;
    font-size: 13px;
  }
  .fh-loading {
    min-height: 260px;
    display: grid;
    place-items: center;
    color: var(--fh-muted);
  }
  .fh-loading svg { animation: fh-spin 1s linear infinite; }
  @keyframes fh-spin { to { transform: rotate(360deg); } }
  @media (max-width: 850px) {
    .fh-grid { grid-template-columns: 1fr; }
  }
  @media (max-width: 600px) {
    .financial-health-page { padding: 18px 14px; }
    .fh-header { flex-direction: column; }
    .fh-details { grid-template-columns: 1fr; }
    .fh-card { padding: 18px; }
  }
`;

export default function FinancialHealth() {
  const [healthData, setHealthData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadHealth = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const result = await financialHealthService.getFinancialHealthScore();
      setHealthData(result);
    } catch (err) {
      setError(apiErrorMessage(err, 'Unable to load your financial health score.'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadHealth();
  }, [loadHealth]);

  const score = useMemo(() => findScore(healthData), [healthData]);
  const status = getScoreStatus(score);

  const details = useMemo(() => {
    if (!healthData || typeof healthData !== 'object' || Array.isArray(healthData)) {
      return [];
    }

    const excluded = new Set([
      'score',
      'health_score',
      'financial_health_score',
      'overall_score',
      'recommendations',
      'suggestions',
      'tips',
      'message',
      'description',
      'status',
      'rating',
      'grade',
    ]);

    return Object.entries(healthData)
      .filter(([key, value]) => !excluded.has(key.toLowerCase()) &&
        (typeof value !== 'object' || value === null))
      .map(([key, value]) => ({
        label: formatLabel(key),
        value: formatValue(value),
      }));
  }, [healthData]);

  const recommendations = useMemo(() => {
    if (!healthData || typeof healthData !== 'object') return [];

    const source =
      healthData.recommendations ??
      healthData.suggestions ??
      healthData.tips ??
      [];

    if (Array.isArray(source)) return source;
    if (typeof source === 'string') return [source];
    return [];
  }, [healthData]);

  const scoreProgress = score === null
    ? 0
    : Math.max(0, Math.min(100, score));

  return (
    <main className="financial-health-page">
      <style>{styles}</style>

      <header className="fh-header">
        <div>
          <div className="fh-eyebrow">AI Financial Intelligence</div>
          <h1>Financial Health</h1>
          <p>Understand your financial position and discover where you can improve.</p>
        </div>

        <button className="fh-refresh" onClick={loadHealth} disabled={loading}>
          <RefreshCw size={16} />
          Refresh score
        </button>
      </header>

      {error && (
        <div className="fh-error" role="alert">
          <AlertCircle size={19} />
          <span>{error}</span>
        </div>
      )}

      {loading ? (
        <div className="fh-loading">
          <div>
            <RefreshCw size={25} />
            <p>Analyzing your financial health...</p>
          </div>
        </div>
      ) : (
        <div className="fh-grid">
          <section className="fh-card fh-score-card">
            <div className="fh-card-heading">
              <span className="fh-icon"><HeartPulse size={20} /></span>
              Overall health score
            </div>

            <div className="fh-score-wrap">
              <div
                className="fh-score-ring"
                style={{
                  '--score-color': status.color,
                  '--score-progress': `${scoreProgress}%`,
                }}
              >
                <div className="fh-score-number">
                  <strong>{score === null ? '—' : Math.round(score)}</strong>
                  <span>OUT OF 100</span>
                </div>
              </div>

              <div className="fh-status" style={{ color: status.color }}>
                {status.label}
              </div>
              <p className="fh-description">{status.description}</p>
            </div>

            <div className="fh-info">
              <Info size={17} />
              <span>
                Your score is calculated by the financial health engine using
                your financial information. Keep your transactions, savings,
                and debt records up to date for a more useful assessment.
              </span>
            </div>
          </section>

          <section className="fh-card">
            <div className="fh-card-heading">
              <span className="fh-icon"><Activity size={20} /></span>
              Health assessment
            </div>

            {details.length > 0 ? (
              <div className="fh-details">
                {details.map((item) => (
                  <div className="fh-detail" key={item.label}>
                    <span className="fh-detail-label">{item.label}</span>
                    <strong className="fh-detail-value">{item.value}</strong>
                  </div>
                ))}
              </div>
            ) : (
              <div className="fh-empty">
                {healthData
                  ? 'The score endpoint did not return additional assessment fields.'
                  : 'No financial health assessment is available yet.'}
              </div>
            )}

            {healthData?.message && (
              <div className="fh-info">
                <Info size={17} />
                <span>{healthData.message}</span>
              </div>
            )}

            {healthData?.description && (
              <div className="fh-info">
                <Sparkles size={17} />
                <span>{healthData.description}</span>
              </div>
            )}
          </section>
        </div>
      )}

      {!loading && (
        <section className="fh-card fh-data-section">
          <div className="fh-card-heading">
            <span className="fh-icon"><ShieldCheck size={20} /></span>
            Improvement guidance
          </div>

          {recommendations.length > 0 ? (
            <div className="fh-list">
              {recommendations.map((item, index) => (
                <div className="fh-list-item" key={index}>
                  <CheckCircle2 size={17} />
                  <span>
                    {typeof item === 'string'
                      ? item
                      : item?.description ?? item?.message ?? item?.title ?? formatValue(item)}
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="fh-empty">
              <TrendingUp size={22} />
              <p>
                {healthData
                  ? 'No specific recommendations were returned by the health score endpoint.'
                  : 'Your improvement guidance will appear when a health assessment is available.'}
              </p>
            </div>
          )}
        </section>
      )}

      <div className="fh-info">
        <ArrowUpRight size={17} />
        <span>
          Your financial health score is an assessment of your recorded financial
          activity, not a guarantee of future financial outcomes.
        </span>
      </div>
    </main>
  );
}
