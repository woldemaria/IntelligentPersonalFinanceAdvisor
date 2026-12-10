import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Plus,
  PiggyBank,
  Target,
  TrendingUp,
  Wallet,
  Search,
  RefreshCw,
  MoreVertical,
  Pencil,
  Trash2,
  ArrowDownToLine,
  CalendarDays,
  X,
  CheckCircle2,
  Clock,
  AlertCircle,
  Sparkles,
} from 'lucide-react';

import api, { apiErrorMessage } from '../services/api';

const CURRENCIES = ['ETB', 'USD', 'EUR', 'GBP'];

const EMPTY_FORM = {
  name: '',
  description: '',
  target_amount: '',
  currency: 'ETB',
  target_date: '',
};

function getItems(response) {
  const data = response?.data ?? response;

  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.items)) return data.items;
  if (Array.isArray(data?.goals)) return data.goals;

  return [];
}

function money(value, currency = 'ETB') {
  const amount = Number(value ?? 0);

  if (!Number.isFinite(amount)) return '—';

  try {
    return new Intl.NumberFormat('en-ET', {
      style: 'currency',
      currency,
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `${currency} ${amount.toLocaleString()}`;
  }
}

function formatDate(value) {
  if (!value) return 'No target date';

  const date = new Date(`${value}`.slice(0, 10) + 'T00:00:00');

  if (Number.isNaN(date.getTime())) return 'No target date';

  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
}

function getProgress(goal) {
  const value = Number(
    goal.progress_percentage ??
    (Number(goal.target_amount) > 0
      ? (Number(goal.saved_amount || 0) / Number(goal.target_amount)) * 100
      : 0)
  );

  return Math.min(100, Math.max(0, Number.isFinite(value) ? value : 0));
}

function Modal({ title, onClose, children }) {
  return (
    <div className="savings-modal-overlay" onMouseDown={onClose}>
      <section
        className="savings-modal"
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="savings-modal-header">
          <div>
            <span className="savings-eyebrow">SAVINGS MANAGEMENT</span>
            <h2>{title}</h2>
          </div>
          <button className="savings-icon-button" onClick={onClose} aria-label="Close">
            <X size={19} />
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}

export default function Savings() {
  const [goals, setGoals] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [modal, setModal] = useState(null);
  const [selectedGoal, setSelectedGoal] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [depositAmount, setDepositAmount] = useState('');

  const loadSavings = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const [goalsResponse, summaryResponse] = await Promise.all([
        api.get('/savings-goals/', {
          params: { active_only: false, limit: 100 },
        }),
        api.get('/savings-goals/summary'),
      ]);

      setGoals(getItems(goalsResponse));

      const summaryData = summaryResponse?.data ?? summaryResponse;
      setSummary(summaryData);
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSavings();
  }, [loadSavings]);

  const filteredGoals = useMemo(() => {
    const query = search.trim().toLowerCase();

    return goals.filter((goal) => {
      const matchesSearch =
        !query ||
        goal.name?.toLowerCase().includes(query) ||
        goal.description?.toLowerCase().includes(query);

      const status = goal.status || (goal.is_completed ? 'completed' : 'active');

      const matchesFilter =
        filter === 'all' ||
        (filter === 'active' && status === 'active') ||
        (filter === 'completed' && status === 'completed') ||
        (filter === 'cancelled' && status === 'cancelled');

      return matchesSearch && matchesFilter;
    });
  }, [goals, search, filter]);

  const totals = useMemo(() => {
    const activeGoals = goals.filter((goal) => goal.status === 'active');
    const completedGoals = goals.filter(
      (goal) => goal.status === 'completed' || goal.is_completed
    );

    return {
      totalSaved: summary?.total_saved ??
        goals.reduce((total, goal) => total + Number(goal.saved_amount || 0), 0),
      totalTarget: summary?.total_target ??
        goals.reduce((total, goal) => total + Number(goal.target_amount || 0), 0),
      active: summary?.active_goals ?? activeGoals.length,
      completed: summary?.completed_goals ?? completedGoals.length,
      remaining: summary?.total_remaining ??
        goals.reduce((total, goal) => {
          return total + Math.max(
            0,
            Number(goal.target_amount || 0) - Number(goal.saved_amount || 0)
          );
        }, 0),
    };
  }, [goals, summary]);

  const openCreate = () => {
    setSelectedGoal(null);
    setForm(EMPTY_FORM);
    setError('');
    setModal('goal');
  };

  const openEdit = (goal) => {
    setSelectedGoal(goal);
    setForm({
      name: goal.name || '',
      description: goal.description || '',
      target_amount: goal.target_amount ?? '',
      currency: goal.currency || 'ETB',
      target_date: goal.target_date
        ? String(goal.target_date).slice(0, 10)
        : '',
    });
    setError('');
    setModal('goal');
  };

  const openDeposit = (goal) => {
    setSelectedGoal(goal);
    setDepositAmount('');
    setError('');
    setModal('deposit');
  };

  const closeModal = () => {
    if (saving) return;
    setModal(null);
    setSelectedGoal(null);
    setError('');
  };

  const handleGoalSubmit = async (event) => {
    event.preventDefault();

    const target = Number(form.target_amount);

    if (!form.name.trim() || !Number.isFinite(target) || target <= 0) {
      setError('Enter a goal name and a target amount greater than zero.');
      return;
    }

    const payload = {
      name: form.name.trim(),
      description: form.description.trim() || null,
      target_amount: target,
      currency: form.currency,
      target_date: form.target_date || null,
    };

    setSaving(true);
    setError('');

    try {
      if (selectedGoal) {
        await api.put(`/savings-goals/${selectedGoal.id}`, payload);
        setNotice('Savings goal updated successfully.');
      } else {
        await api.post('/savings-goals/', payload);
        setNotice('Savings goal created successfully.');
      }

      setModal(null);
      setSelectedGoal(null);
      await loadSavings();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDeposit = async (event) => {
    event.preventDefault();

    const amount = Number(depositAmount);

    if (!Number.isFinite(amount) || amount <= 0) {
      setError('Enter a deposit amount greater than zero.');
      return;
    }

    setSaving(true);
    setError('');

    try {
      await api.post(`/savings-goals/${selectedGoal.id}/deposit`, { amount });
      setNotice('Deposit recorded successfully.');
      setModal(null);
      setSelectedGoal(null);
      await loadSavings();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (goal) => {
    const confirmed = window.confirm(
      `Delete the savings goal "${goal.name}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    setSaving(true);
    setError('');

    try {
      await api.delete(`/savings-goals/${goal.id}`);
      setNotice('Savings goal deleted.');
      await loadSavings();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const dismissNotice = () => setNotice('');

  return (
    <main className="savings-page">
      <style>{`
        .savings-page {
          --sv-ink: #10243e;
          --sv-muted: #718198;
          --sv-blue: #2563eb;
          --sv-green: #059669;
          --sv-border: #e7edf5;
          color: var(--sv-ink);
          width: 100%;
          max-width: 1500px;
          margin: 0 auto;
          padding: 28px;
        }
        .savings-page * { box-sizing: border-box; }
        .savings-header {
          display: flex; justify-content: space-between; align-items: center;
          gap: 20px; margin-bottom: 26px;
        }
        .savings-eyebrow {
          display: block; color: #64809e; font-size: 10px;
          font-weight: 800; letter-spacing: 1.5px; margin-bottom: 7px;
        }
        .savings-header h1 { margin: 0; font-size: clamp(25px, 3vw, 32px); letter-spacing: -1px; }
        .savings-subtitle { color: var(--sv-muted); margin: 8px 0 0; font-size: 14px; }
        .savings-primary-button {
          border: 0; border-radius: 11px; padding: 12px 17px;
          background: linear-gradient(120deg, #2563eb, #0f9b83);
          color: white; font-weight: 700; display: inline-flex;
          align-items: center; gap: 9px; cursor: pointer;
          box-shadow: 0 7px 18px #2563eb2b;
        }
        .savings-primary-button:disabled { opacity: .6; cursor: wait; }
        .savings-metrics {
          display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 15px; margin-bottom: 25px;
        }
        .savings-metric {
          background: white; border: 1px solid var(--sv-border);
          border-radius: 16px; padding: 19px; min-width: 0;
          box-shadow: 0 5px 18px #18385b08;
        }
        .savings-metric-top { display: flex; justify-content: space-between; align-items: center; }
        .savings-metric-icon {
          width: 39px; height: 39px; border-radius: 12px;
          display: grid; place-items: center;
        }
        .savings-metric-label { color: var(--sv-muted); font-size: 12px; font-weight: 650; }
        .savings-metric-value {
          font-size: clamp(19px, 2vw, 25px); font-weight: 800;
          margin-top: 13px; letter-spacing: -.7px; overflow-wrap: anywhere;
        }
        .savings-metric-note { color: var(--sv-muted); font-size: 11px; margin-top: 5px; }
        .savings-toolbar {
          display: flex; justify-content: space-between; align-items: center;
          gap: 14px; margin: 26px 0 17px; flex-wrap: wrap;
        }
        .savings-toolbar h2 { font-size: 18px; margin: 0; }
        .savings-controls { display: flex; gap: 10px; flex-wrap: wrap; }
        .savings-search {
          display: flex; align-items: center; gap: 8px; background: white;
          border: 1px solid var(--sv-border); border-radius: 10px;
          padding: 0 11px; min-width: 220px;
        }
        .savings-search input {
          border: 0; outline: 0; padding: 10px 0; width: 100%;
          color: var(--sv-ink); background: transparent; font-size: 13px;
        }
        .savings-filter {
          border: 1px solid var(--sv-border); border-radius: 10px;
          background: white; padding: 9px 12px; color: var(--sv-ink);
          font-size: 13px; outline: 0;
        }
        .savings-goal-grid {
          display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 16px;
        }
        .savings-goal-card {
          background: white; border: 1px solid var(--sv-border);
          border-radius: 17px; padding: 20px; min-width: 0;
          box-shadow: 0 5px 18px #18385b08;
        }
        .savings-goal-top { display: flex; justify-content: space-between; gap: 12px; }
        .savings-goal-title-wrap { display: flex; gap: 12px; min-width: 0; }
        .savings-goal-icon {
          flex: 0 0 43px; height: 43px; border-radius: 13px;
          display: grid; place-items: center; color: #087e68;
          background: linear-gradient(140deg, #d9f8ed, #e3f0ff);
        }
        .savings-goal-title { font-size: 15px; font-weight: 800; margin: 1px 0 5px; overflow-wrap: anywhere; }
        .savings-goal-description {
          font-size: 12px; color: var(--sv-muted); margin: 0;
          line-height: 1.5; overflow-wrap: anywhere;
        }
        .savings-card-actions { display: flex; gap: 4px; }
        .savings-icon-button {
          width: 34px; height: 34px; display: grid; place-items: center;
          border: 1px solid var(--sv-border); border-radius: 9px;
          background: white; color: #64748b; cursor: pointer;
        }
        .savings-icon-button:hover { background: #f1f6fc; color: var(--sv-blue); }
        .savings-status {
          display: inline-flex; align-items: center; gap: 5px;
          border-radius: 20px; padding: 5px 9px; font-size: 10px;
          font-weight: 800; text-transform: capitalize;
        }
        .savings-status.active { background: #e8f8f1; color: #087b55; }
        .savings-status.completed { background: #eaf1ff; color: #2857b9; }
        .savings-status.cancelled { background: #f1f3f6; color: #64748b; }
        .savings-progress-area { margin-top: 22px; }
        .savings-progress-labels {
          display: flex; justify-content: space-between; gap: 10px;
          font-size: 12px; margin-bottom: 9px;
        }
        .savings-progress-labels strong { font-weight: 800; }
        .savings-progress-track {
          height: 9px; border-radius: 20px; overflow: hidden;
          background: #edf2f7;
        }
        .savings-progress-fill {
          height: 100%; border-radius: inherit;
          background: linear-gradient(90deg, #2563eb, #10b981);
          transition: width .35s ease;
        }
        .savings-goal-stats {
          display: grid; grid-template-columns: 1fr 1fr 1fr;
          gap: 10px; margin-top: 17px;
        }
        .savings-goal-stat span {
          display: block; font-size: 10px; color: var(--sv-muted); margin-bottom: 5px;
        }
        .savings-goal-stat strong { font-size: 12px; overflow-wrap: anywhere; }
        .savings-card-footer {
          display: flex; align-items: center; justify-content: space-between;
          gap: 10px; border-top: 1px solid #edf1f6; margin-top: 17px; padding-top: 14px;
        }
        .savings-date {
          display: flex; align-items: center; gap: 6px;
          color: var(--sv-muted); font-size: 11px;
        }
        .savings-deposit-button {
          border: 1px solid #cfe9df; border-radius: 9px;
          color: #087b55; background: #f0fbf6; padding: 8px 11px;
          display: inline-flex; align-items: center; gap: 7px;
          font-size: 11px; font-weight: 800; cursor: pointer;
        }
        .savings-deposit-button:disabled { opacity: .45; cursor: not-allowed; }
        .savings-alert {
          padding: 12px 14px; border-radius: 10px; margin: 12px 0;
          font-size: 13px; display: flex; justify-content: space-between; gap: 12px;
        }
        .savings-alert.error { color: #a52b35; background: #fff0f0; border: 1px solid #ffd9dc; }
        .savings-alert.success { color: #087b55; background: #eaf8f1; border: 1px solid #cceedd; }
        .savings-alert button { border: 0; background: transparent; color: inherit; cursor: pointer; }
        .savings-empty {
          text-align: center; padding: 55px 20px; background: white;
          border: 1px dashed #d6e1ed; border-radius: 16px; color: var(--sv-muted);
        }
        .savings-empty-icon {
          width: 56px; height: 56px; display: grid; place-items: center;
          margin: 0 auto 14px; border-radius: 17px;
          color: #087e68; background: #e7f8f1;
        }
        .savings-empty h3 { color: var(--sv-ink); margin: 0 0 7px; }
        .savings-empty p { font-size: 13px; margin: 0 0 17px; }
        .savings-loading { text-align: center; padding: 50px; color: var(--sv-muted); }
        .savings-modal-overlay {
          position: fixed; inset: 0; z-index: 1000;
          background: #0c1d34a8; display: grid; place-items: center;
          padding: 18px; overflow-y: auto;
        }
        .savings-modal {
          width: 100%; max-width: 510px; background: white;
          border-radius: 18px; padding: 24px;
          box-shadow: 0 25px 80px #07172c40;
        }
        .savings-modal-header {
          display: flex; justify-content: space-between; align-items: flex-start;
          gap: 15px; margin-bottom: 22px;
        }
        .savings-modal-header h2 { margin: 0; font-size: 21px; }
        .savings-form { display: grid; gap: 15px; }
        .savings-field { display: grid; gap: 7px; }
        .savings-field label { font-size: 12px; font-weight: 750; color: #40536b; }
        .savings-field input, .savings-field textarea, .savings-field select {
          width: 100%; border: 1px solid #dce5ef; border-radius: 9px;
          padding: 11px 12px; outline: 0; font: inherit; font-size: 13px;
          color: var(--sv-ink); background: white;
        }
        .savings-field textarea { min-height: 80px; resize: vertical; }
        .savings-field input:focus, .savings-field textarea:focus, .savings-field select:focus {
          border-color: #5790ee; box-shadow: 0 0 0 3px #2563eb14;
        }
        .savings-form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
        .savings-form-actions { display: flex; justify-content: flex-end; gap: 9px; margin-top: 5px; }
        .savings-secondary-button {
          border: 1px solid #dce5ef; background: white; color: #53657b;
          padding: 10px 14px; border-radius: 9px; font-weight: 700; cursor: pointer;
        }
        @media (max-width: 1000px) {
          .savings-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        @media (max-width: 720px) {
          .savings-page { padding: 18px 14px; }
          .savings-header { align-items: flex-start; flex-direction: column; }
          .savings-goal-grid { grid-template-columns: 1fr; }
        }
        @media (max-width: 440px) {
          .savings-metrics { gap: 9px; }
          .savings-metric { padding: 13px; }
          .savings-metric-value { font-size: 18px; }
          .savings-goal-card { padding: 15px; }
          .savings-goal-stats { gap: 6px; }
          .savings-goal-stat strong { font-size: 10px; }
          .savings-form-row { grid-template-columns: 1fr; }
          .savings-search { min-width: 100%; }
        }
      `}</style>

      <header className="savings-header">
        <div>
          <span className="savings-eyebrow">BUILD YOUR FINANCIAL FUTURE</span>
          <h1>Savings Goals</h1>
          <p className="savings-subtitle">
            Set meaningful targets, track your progress, and grow your savings.
          </p>
        </div>

        <button className="savings-primary-button" onClick={openCreate}>
          <Plus size={17} />
          Create savings goal
        </button>
      </header>

      {error && !modal && (
        <div className="savings-alert error">
          <span><AlertCircle size={15} /> {error}</span>
          <button onClick={() => setError('')} aria-label="Dismiss error"><X size={15} /></button>
        </div>
      )}

      {notice && (
        <div className="savings-alert success">
          <span><CheckCircle2 size={15} /> {notice}</span>
          <button onClick={dismissNotice} aria-label="Dismiss message"><X size={15} /></button>
        </div>
      )}

      <section className="savings-metrics">
        <article className="savings-metric">
          <div className="savings-metric-top">
            <span className="savings-metric-label">Total saved</span>
            <span className="savings-metric-icon" style={{ background: '#e5f8ef', color: '#059669' }}>
              <Wallet size={19} />
            </span>
          </div>
          <div className="savings-metric-value">
            {money(totals.totalSaved, summary?.currency || 'ETB')}
          </div>
          <div className="savings-metric-note">Your current savings balance</div>
        </article>

        <article className="savings-metric">
          <div className="savings-metric-top">
            <span className="savings-metric-label">Target amount</span>
            <span className="savings-metric-icon" style={{ background: '#eaf1ff', color: '#2563eb' }}>
              <Target size={19} />
            </span>
          </div>
          <div className="savings-metric-value">
            {money(totals.totalTarget, summary?.currency || 'ETB')}
          </div>
          <div className="savings-metric-note">Combined goal targets</div>
        </article>

        <article className="savings-metric">
          <div className="savings-metric-top">
            <span className="savings-metric-label">Active goals</span>
            <span className="savings-metric-icon" style={{ background: '#e8f7fb', color: '#0e8ba7' }}>
              <TrendingUp size={19} />
            </span>
          </div>
          <div className="savings-metric-value">{totals.active}</div>
          <div className="savings-metric-note">Goals currently in progress</div>
        </article>

        <article className="savings-metric">
          <div className="savings-metric-top">
            <span className="savings-metric-label">Completed goals</span>
            <span className="savings-metric-icon" style={{ background: '#f1edff', color: '#7653d6' }}>
              <CheckCircle2 size={19} />
            </span>
          </div>
          <div className="savings-metric-value">{totals.completed}</div>
          <div className="savings-metric-note">Targets successfully reached</div>
        </article>
      </section>

      <div className="savings-toolbar">
        <div>
          <h2>Your savings goals</h2>
          <p className="savings-subtitle">{goals.length} goal{goals.length === 1 ? '' : 's'} in total</p>
        </div>

        <div className="savings-controls">
          <label className="savings-search">
            <Search size={16} color="#8292a7" />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search goals..."
            />
          </label>

          <select
            className="savings-filter"
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
            aria-label="Filter savings goals"
          >
            <option value="all">All goals</option>
            <option value="active">Active</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
          </select>

          <button
            className="savings-icon-button"
            onClick={loadSavings}
            disabled={loading}
            aria-label="Refresh savings goals"
            title="Refresh"
          >
            <RefreshCw size={16} />
          </button>
        </div>
      </div>

      {loading ? (
        <div className="savings-loading">
          <RefreshCw size={22} />
          <p>Loading your savings goals...</p>
        </div>
      ) : filteredGoals.length === 0 ? (
        <div className="savings-empty">
          <div className="savings-empty-icon"><PiggyBank size={27} /></div>
          <h3>{goals.length ? 'No matching goals' : 'Start building your savings'}</h3>
          <p>
            {goals.length
              ? 'Try another search or filter to find your savings goal.'
              : 'Create your first goal and track every step toward reaching it.'}
          </p>
          {!goals.length && (
            <button className="savings-primary-button" onClick={openCreate}>
              <Plus size={16} /> Create your first goal
            </button>
          )}
        </div>
      ) : (
        <section className="savings-goal-grid">
          {filteredGoals.map((goal) => {
            const progress = getProgress(goal);
            const status = goal.status || (goal.is_completed ? 'completed' : 'active');
            const currency = goal.currency || 'ETB';
            const completed = status === 'completed' || goal.is_completed;

            return (
              <article className="savings-goal-card" key={goal.id}>
                <div className="savings-goal-top">
                  <div className="savings-goal-title-wrap">
                    <div className="savings-goal-icon"><PiggyBank size={21} /></div>
                    <div>
                      <h3 className="savings-goal-title">{goal.name}</h3>
                      <p className="savings-goal-description">
                        {goal.description || 'Keep moving toward your financial target.'}
                      </p>
                    </div>
                  </div>

                  <div className="savings-card-actions">
                    {status !== 'completed' && (
                      <button
                        className="savings-icon-button"
                        onClick={() => openEdit(goal)}
                        title="Edit goal"
                        aria-label={`Edit ${goal.name}`}
                      >
                        <Pencil size={15} />
                      </button>
                    )}
                    <button
                      className="savings-icon-button"
                      onClick={() => handleDelete(goal)}
                      title="Delete goal"
                      aria-label={`Delete ${goal.name}`}
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                </div>

                <div style={{ marginTop: 15 }}>
                  <span className={`savings-status ${status}`}>
                    {completed ? <CheckCircle2 size={12} /> : <Clock size={12} />}
                    {status}
                  </span>
                </div>

                <div className="savings-progress-area">
                  <div className="savings-progress-labels">
                    <span>Progress</span>
                    <strong>{progress.toFixed(1)}%</strong>
                  </div>
                  <div
                    className="savings-progress-track"
                    role="progressbar"
                    aria-valuenow={progress}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-label={`${goal.name} progress`}
                  >
                    <div
                      className="savings-progress-fill"
                      style={{ width: `${progress}%` }}
                    />
                  </div>
                </div>

                <div className="savings-goal-stats">
                  <div className="savings-goal-stat">
                    <span>Saved</span>
                    <strong>{money(goal.saved_amount, currency)}</strong>
                  </div>
                  <div className="savings-goal-stat">
                    <span>Target</span>
                    <strong>{money(goal.target_amount, currency)}</strong>
                  </div>
                  <div className="savings-goal-stat">
                    <span>Remaining</span>
                    <strong>
                      {money(
                        goal.remaining_amount ??
                          Math.max(0, Number(goal.target_amount || 0) - Number(goal.saved_amount || 0)),
                        currency
                      )}
                    </strong>
                  </div>
                </div>

                <div className="savings-card-footer">
                  <span className="savings-date">
                    <CalendarDays size={14} />
                    {formatDate(goal.target_date)}
                  </span>

                  <button
                    className="savings-deposit-button"
                    onClick={() => openDeposit(goal)}
                    disabled={completed || status !== 'active'}
                  >
                    <ArrowDownToLine size={14} />
                    Add deposit
                  </button>
                </div>
              </article>
            );
          })}
        </section>
      )}

      {modal === 'goal' && (
        <Modal
          title={selectedGoal ? 'Edit savings goal' : 'Create savings goal'}
          onClose={closeModal}
        >
          {error && <div className="savings-alert error">{error}</div>}

          <form className="savings-form" onSubmit={handleGoalSubmit}>
            <div className="savings-field">
              <label htmlFor="savings-name">Goal name</label>
              <input
                id="savings-name"
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                placeholder="e.g. Emergency fund"
                maxLength={150}
                required
              />
            </div>

            <div className="savings-field">
              <label htmlFor="savings-description">Description</label>
              <textarea
                id="savings-description"
                value={form.description}
                onChange={(event) => setForm({ ...form, description: event.target.value })}
                placeholder="What are you saving for?"
              />
            </div>

            <div className="savings-form-row">
              <div className="savings-field">
                <label htmlFor="savings-target">Target amount</label>
                <input
                  id="savings-target"
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={form.target_amount}
                  onChange={(event) => setForm({ ...form, target_amount: event.target.value })}
                  placeholder="0.00"
                  required
                />
              </div>

              <div className="savings-field">
                <label htmlFor="savings-currency">Currency</label>
                <select
                  id="savings-currency"
                  value={form.currency}
                  onChange={(event) => setForm({ ...form, currency: event.target.value })}
                >
                  {CURRENCIES.map((currency) => (
                    <option key={currency} value={currency}>{currency}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="savings-field">
              <label htmlFor="savings-date">Target date (optional)</label>
              <input
                id="savings-date"
                type="date"
                value={form.target_date}
                onChange={(event) => setForm({ ...form, target_date: event.target.value })}
              />
            </div>

            <div className="savings-form-actions">
              <button type="button" className="savings-secondary-button" onClick={closeModal}>
                Cancel
              </button>
              <button type="submit" className="savings-primary-button" disabled={saving}>
                {saving ? 'Saving...' : selectedGoal ? 'Save changes' : 'Create goal'}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {modal === 'deposit' && selectedGoal && (
        <Modal title="Add to your savings" onClose={closeModal}>
          {error && <div className="savings-alert error">{error}</div>}

          <div style={{
            background: '#f0f7ff',
            border: '1px solid #dceafe',
            borderRadius: 12,
            padding: 14,
            marginBottom: 18,
          }}>
            <span className="savings-eyebrow">SELECTED GOAL</span>
            <strong style={{ display: 'block', marginBottom: 5 }}>{selectedGoal.name}</strong>
            <span style={{ color: '#60738b', fontSize: 12 }}>
              Current balance: {money(selectedGoal.saved_amount, selectedGoal.currency)}
            </span>
          </div>

          <form className="savings-form" onSubmit={handleDeposit}>
            <div className="savings-field">
              <label htmlFor="deposit-amount">Deposit amount ({selectedGoal.currency || 'ETB'})</label>
              <input
                id="deposit-amount"
                type="number"
                min="0.01"
                step="0.01"
                value={depositAmount}
                onChange={(event) => setDepositAmount(event.target.value)}
                placeholder="Enter amount"
                autoFocus
                required
              />
            </div>

            <p style={{ color: '#718198', fontSize: 12, lineHeight: 1.5, margin: 0 }}>
              This deposit updates the savings goal balance and its progress toward the target.
            </p>

            <div className="savings-form-actions">
              <button type="button" className="savings-secondary-button" onClick={closeModal}>
                Cancel
              </button>
              <button type="submit" className="savings-primary-button" disabled={saving}>
                {saving ? 'Recording...' : 'Record deposit'}
              </button>
            </div>
          </form>
        </Modal>
      )}
    </main>
  );
}
