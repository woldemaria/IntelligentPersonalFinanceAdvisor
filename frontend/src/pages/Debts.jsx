import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Plus,
  Landmark,
  Wallet,
  TrendingDown,
  CheckCircle2,
  Search,
  RefreshCw,
  Pencil,
  Trash2,
  ArrowDownToLine,
  X,
  AlertCircle,
  Clock,
  Percent,
} from 'lucide-react';

import api, { apiErrorMessage } from '../services/api';

const CURRENCIES = ['ETB', 'USD', 'EUR', 'GBP'];

const EMPTY_FORM = {
  name: '',
  principal_amount: '',
  interest_rate: '0',
  currency: 'ETB',
};

function extractItems(response) {
  const data = response?.data ?? response;

  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.items)) return data.items;
  if (Array.isArray(data?.debts)) return data.debts;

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

function percent(value) {
  const number = Number(value ?? 0);
  return `${(Number.isFinite(number) ? number : 0).toFixed(1)}%`;
}

function getStatus(debt) {
  return debt.status || (debt.is_paid ? 'paid' : 'active');
}

function getProgress(debt) {
  if (debt.repayment_percentage != null) {
    return Math.min(100, Math.max(0, Number(debt.repayment_percentage) || 0));
  }

  const principal = Number(debt.principal_amount || 0);
  const repaid = Number(
    debt.amount_repaid ??
    Math.max(0, principal - Number(debt.outstanding_balance || 0))
  );

  return principal > 0 ? Math.min(100, Math.max(0, (repaid / principal) * 100)) : 0;
}

function Modal({ title, onClose, children }) {
  return (
    <div className="debts-modal-overlay" onMouseDown={onClose}>
      <section
        className="debts-modal"
        role="dialog"
        aria-modal="true"
        aria-label={title}
        onMouseDown={(event) => event.stopPropagation()}
      >
        <div className="debts-modal-header">
          <div>
            <span className="debts-eyebrow">DEBT MANAGEMENT</span>
            <h2>{title}</h2>
          </div>
          <button className="debts-icon-button" onClick={onClose} aria-label="Close">
            <X size={19} />
          </button>
        </div>
        {children}
      </section>
    </div>
  );
}

export default function Debts() {
  const [debts, setDebts] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [modal, setModal] = useState(null);
  const [selectedDebt, setSelectedDebt] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [repaymentAmount, setRepaymentAmount] = useState('');
  const [progress, setProgress] = useState(null);
  const [progressLoading, setProgressLoading] = useState(false);

  const loadDebts = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const [debtResponse, summaryResponse] = await Promise.all([
        api.get('/debts/', {
          params: { active_only: false, limit: 100 },
        }),
        api.get('/debts/summary'),
      ]);

      setDebts(extractItems(debtResponse));
      setSummary(summaryResponse?.data ?? summaryResponse);
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDebts();
  }, [loadDebts]);

  const totals = useMemo(() => {
    return {
      total: summary?.total_debts ?? debts.length,
      active: summary?.active_debts ??
        debts.filter((debt) => getStatus(debt) === 'active').length,
      paid: summary?.paid_debts ??
        debts.filter((debt) => getStatus(debt) === 'paid').length,
      principal: summary?.total_principal ??
        debts.reduce((sum, debt) => sum + Number(debt.principal_amount || 0), 0),
      repaid: summary?.total_repaid ??
        debts.reduce((sum, debt) => sum + Number(debt.amount_repaid || 0), 0),
      outstanding: summary?.total_outstanding ??
        debts.reduce((sum, debt) => sum + Number(debt.outstanding_balance || 0), 0),
    };
  }, [debts, summary]);

  const filteredDebts = useMemo(() => {
    const query = search.trim().toLowerCase();

    return debts.filter((debt) => {
      const matchesSearch = !query || debt.name?.toLowerCase().includes(query);
      const status = getStatus(debt);

      const matchesFilter =
        filter === 'all' ||
        (filter === 'active' && status === 'active') ||
        (filter === 'paid' && status === 'paid');

      return matchesSearch && matchesFilter;
    });
  }, [debts, search, filter]);

  const openCreate = () => {
    setSelectedDebt(null);
    setForm(EMPTY_FORM);
    setError('');
    setModal('debt');
  };

  const openEdit = (debt) => {
    setSelectedDebt(debt);
    setForm({
      name: debt.name || '',
      principal_amount: debt.principal_amount ?? '',
      interest_rate: debt.interest_rate ?? '0',
      currency: debt.currency || 'ETB',
    });
    setError('');
    setModal('debt');
  };

  const openRepayment = (debt) => {
    setSelectedDebt(debt);
    setRepaymentAmount('');
    setError('');
    setModal('repayment');
  };

  const closeModal = () => {
    if (saving) return;
    setModal(null);
    setSelectedDebt(null);
    setError('');
  };

  const handleDebtSubmit = async (event) => {
    event.preventDefault();

    const principal = Number(form.principal_amount);
    const interest = Number(form.interest_rate);

    if (!form.name.trim()) {
      setError('Enter a debt name.');
      return;
    }

    if (!Number.isFinite(principal) || principal <= 0) {
      setError('Principal amount must be greater than zero.');
      return;
    }

    if (!Number.isFinite(interest) || interest < 0) {
      setError('Interest rate cannot be negative.');
      return;
    }

    const payload = {
      name: form.name.trim(),
      principal_amount: principal,
      interest_rate: interest,
      currency: form.currency,
    };

    setSaving(true);
    setError('');

    try {
      if (selectedDebt) {
        await api.put(`/debts/${selectedDebt.id}`, payload);
        setNotice('Debt updated successfully.');
      } else {
        await api.post('/debts/', payload);
        setNotice('Debt created successfully.');
      }

      setModal(null);
      setSelectedDebt(null);
      await loadDebts();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleRepayment = async (event) => {
    event.preventDefault();

    const amount = Number(repaymentAmount);
    const outstanding = Number(selectedDebt?.outstanding_balance || 0);

    if (!Number.isFinite(amount) || amount <= 0) {
      setError('Enter a repayment amount greater than zero.');
      return;
    }

    if (amount > outstanding) {
      setError('Repayment cannot exceed the outstanding balance.');
      return;
    }

    setSaving(true);
    setError('');

    try {
      await api.post(`/debts/${selectedDebt.id}/repay`, { amount });
      setNotice('Debt repayment recorded successfully.');
      setModal(null);
      setSelectedDebt(null);
      await loadDebts();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (debt) => {
    if (!window.confirm(`Delete the debt "${debt.name}"?`)) return;

    setSaving(true);
    setError('');

    try {
      await api.delete(`/debts/${debt.id}`);
      setNotice('Debt deleted successfully.');
      await loadDebts();
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const viewProgress = async (debt) => {
    setSelectedDebt(debt);
    setProgress(null);
    setProgressLoading(true);
    setError('');
    setModal('progress');

    try {
      const response = await api.get(`/debts/${debt.id}/progress`);
      setProgress(response?.data ?? response);
    } catch (err) {
      setError(apiErrorMessage(err));
    } finally {
      setProgressLoading(false);
    }
  };

  return (
    <main className="debts-page">
      <style>{`
        .debts-page {
          --db-ink: #10243e;
          --db-muted: #718198;
          --db-border: #e7edf5;
          width: 100%; max-width: 1500px; margin: 0 auto;
          padding: 28px; color: var(--db-ink);
        }
        .debts-page * { box-sizing: border-box; }
        .debts-eyebrow {
          display: block; color: #64809e; font-size: 10px;
          font-weight: 800; letter-spacing: 1.5px; margin-bottom: 7px;
        }
        .debts-header {
          display: flex; justify-content: space-between; align-items: center;
          gap: 20px; margin-bottom: 26px;
        }
        .debts-header h1 { margin: 0; font-size: clamp(25px, 3vw, 32px); letter-spacing: -1px; }
        .debts-subtitle { color: var(--db-muted); margin: 8px 0 0; font-size: 14px; }
        .debts-primary-button {
          border: 0; border-radius: 11px; padding: 12px 17px;
          background: linear-gradient(120deg, #2563eb, #0f9b83);
          color: white; font-weight: 700; display: inline-flex;
          align-items: center; gap: 9px; cursor: pointer;
          box-shadow: 0 7px 18px #2563eb2b;
        }
        .debts-primary-button:disabled { opacity: .6; cursor: wait; }
        .debts-metrics {
          display: grid; grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 15px; margin-bottom: 25px;
        }
        .debts-metric {
          background: white; border: 1px solid var(--db-border);
          border-radius: 16px; padding: 19px; min-width: 0;
          box-shadow: 0 5px 18px #18385b08;
        }
        .debts-metric-top { display: flex; justify-content: space-between; align-items: center; }
        .debts-metric-label { color: var(--db-muted); font-size: 12px; font-weight: 650; }
        .debts-metric-icon {
          width: 39px; height: 39px; border-radius: 12px;
          display: grid; place-items: center;
        }
        .debts-metric-value {
          font-size: clamp(19px, 2vw, 25px); font-weight: 800;
          margin-top: 13px; letter-spacing: -.7px; overflow-wrap: anywhere;
        }
        .debts-metric-note { color: var(--db-muted); font-size: 11px; margin-top: 5px; }
        .debts-toolbar {
          display: flex; justify-content: space-between; align-items: center;
          gap: 14px; margin: 26px 0 17px; flex-wrap: wrap;
        }
        .debts-toolbar h2 { font-size: 18px; margin: 0; }
        .debts-controls { display: flex; gap: 10px; flex-wrap: wrap; }
        .debts-search {
          display: flex; align-items: center; gap: 8px; background: white;
          border: 1px solid var(--db-border); border-radius: 10px;
          padding: 0 11px; min-width: 220px;
        }
        .debts-search input {
          border: 0; outline: 0; padding: 10px 0; width: 100%;
          color: var(--db-ink); background: transparent; font-size: 13px;
        }
        .debts-filter {
          border: 1px solid var(--db-border); border-radius: 10px;
          background: white; padding: 9px 12px; color: var(--db-ink);
          font-size: 13px; outline: 0;
        }
        .debts-grid {
          display: grid; grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 16px;
        }
        .debts-card {
          background: white; border: 1px solid var(--db-border);
          border-radius: 17px; padding: 20px; min-width: 0;
          box-shadow: 0 5px 18px #18385b08;
        }
        .debts-card-top { display: flex; justify-content: space-between; gap: 12px; }
        .debts-title-wrap { display: flex; gap: 12px; min-width: 0; }
        .debts-card-icon {
          flex: 0 0 43px; height: 43px; border-radius: 13px;
          display: grid; place-items: center; color: #087e68;
          background: linear-gradient(140deg, #d9f8ed, #e3f0ff);
        }
        .debts-card-title { font-size: 15px; font-weight: 800; margin: 1px 0 5px; overflow-wrap: anywhere; }
        .debts-card-subtitle { font-size: 12px; color: var(--db-muted); margin: 0; }
        .debts-actions { display: flex; gap: 4px; }
        .debts-icon-button {
          width: 34px; height: 34px; display: grid; place-items: center;
          border: 1px solid var(--db-border); border-radius: 9px;
          background: white; color: #64748b; cursor: pointer;
        }
        .debts-icon-button:hover { background: #f1f6fc; color: #2563eb; }
        .debts-status {
          display: inline-flex; align-items: center; gap: 5px;
          border-radius: 20px; padding: 5px 9px; font-size: 10px;
          font-weight: 800; text-transform: capitalize;
        }
        .debts-status.active { background: #e8f8f1; color: #087b55; }
        .debts-status.paid { background: #eaf1ff; color: #2857b9; }
        .debts-progress-area { margin-top: 20px; }
        .debts-progress-labels {
          display: flex; justify-content: space-between; gap: 10px;
          font-size: 12px; margin-bottom: 9px;
        }
        .debts-progress-track { height: 9px; border-radius: 20px; overflow: hidden; background: #edf2f7; }
        .debts-progress-fill {
          height: 100%; border-radius: inherit;
          background: linear-gradient(90deg, #2563eb, #10b981);
          transition: width .35s ease;
        }
        .debts-stats {
          display: grid; grid-template-columns: 1fr 1fr 1fr;
          gap: 10px; margin-top: 17px;
        }
        .debts-stat span { display: block; font-size: 10px; color: var(--db-muted); margin-bottom: 5px; }
        .debts-stat strong { font-size: 12px; overflow-wrap: anywhere; }
        .debts-card-footer {
          display: flex; align-items: center; justify-content: space-between;
          gap: 10px; border-top: 1px solid #edf1f6; margin-top: 17px; padding-top: 14px;
        }
        .debts-text-button {
          border: 0; color: #2563eb; background: transparent;
          font-size: 11px; font-weight: 800; cursor: pointer; padding: 5px;
        }
        .debts-repay-button {
          border: 1px solid #cfe9df; border-radius: 9px;
          color: #087b55; background: #f0fbf6; padding: 8px 11px;
          display: inline-flex; align-items: center; gap: 7px;
          font-size: 11px; font-weight: 800; cursor: pointer;
        }
        .debts-repay-button:disabled { opacity: .45; cursor: not-allowed; }
        .debts-alert {
          padding: 12px 14px; border-radius: 10px; margin: 12px 0;
          font-size: 13px; display: flex; justify-content: space-between; gap: 12px;
        }
        .debts-alert.error { color: #a52b35; background: #fff0f0; border: 1px solid #ffd9dc; }
        .debts-alert.success { color: #087b55; background: #eaf8f1; border: 1px solid #cceedd; }
        .debts-alert button { border: 0; background: transparent; color: inherit; cursor: pointer; }
        .debts-empty {
          text-align: center; padding: 55px 20px; background: white;
          border: 1px dashed #d6e1ed; border-radius: 16px; color: var(--db-muted);
        }
        .debts-empty-icon {
          width: 56px; height: 56px; display: grid; place-items: center;
          margin: 0 auto 14px; border-radius: 17px;
          color: #087e68; background: #e7f8f1;
        }
        .debts-empty h3 { color: var(--db-ink); margin: 0 0 7px; }
        .debts-empty p { font-size: 13px; margin: 0 0 17px; }
        .debts-loading { text-align: center; padding: 50px; color: var(--db-muted); }
        .debts-modal-overlay {
          position: fixed; inset: 0; z-index: 1000;
          background: #0c1d34a8; display: grid; place-items: center;
          padding: 18px; overflow-y: auto;
        }
        .debts-modal {
          width: 100%; max-width: 510px; background: white;
          border-radius: 18px; padding: 24px;
          box-shadow: 0 25px 80px #07172c40;
        }
        .debts-modal-header {
          display: flex; justify-content: space-between; align-items: flex-start;
          gap: 15px; margin-bottom: 22px;
        }
        .debts-modal-header h2 { margin: 0; font-size: 21px; }
        .debts-form { display: grid; gap: 15px; }
        .debts-field { display: grid; gap: 7px; }
        .debts-field label { font-size: 12px; font-weight: 750; color: #40536b; }
        .debts-field input, .debts-field select {
          width: 100%; border: 1px solid #dce5ef; border-radius: 9px;
          padding: 11px 12px; outline: 0; font: inherit; font-size: 13px;
          color: var(--db-ink); background: white;
        }
        .debts-field input:focus, .debts-field select:focus {
          border-color: #5790ee; box-shadow: 0 0 0 3px #2563eb14;
        }
        .debts-form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
        .debts-form-actions { display: flex; justify-content: flex-end; gap: 9px; margin-top: 5px; }
        .debts-secondary-button {
          border: 1px solid #dce5ef; background: white; color: #53657b;
          padding: 10px 14px; border-radius: 9px; font-weight: 700; cursor: pointer;
        }
        .debts-progress-detail { display: grid; gap: 13px; }
        .debts-detail-row {
          display: flex; justify-content: space-between; gap: 12px;
          padding-bottom: 11px; border-bottom: 1px solid #edf1f6; font-size: 13px;
        }
        .debts-detail-row span { color: var(--db-muted); }
        .debts-detail-row strong { text-align: right; }
        @media (max-width: 1000px) { .debts-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
        @media (max-width: 720px) {
          .debts-page { padding: 18px 14px; }
          .debts-header { align-items: flex-start; flex-direction: column; }
          .debts-grid { grid-template-columns: 1fr; }
        }
        @media (max-width: 440px) {
          .debts-metrics { gap: 9px; }
          .debts-metric { padding: 13px; }
          .debts-metric-value { font-size: 18px; }
          .debts-card { padding: 15px; }
          .debts-stats { gap: 6px; }
          .debts-stat strong { font-size: 10px; }
          .debts-form-row { grid-template-columns: 1fr; }
          .debts-search { min-width: 100%; }
        }
      `}</style>

      <header className="debts-header">
        <div>
          <span className="debts-eyebrow">TAKE CONTROL OF YOUR LIABILITIES</span>
          <h1>Debt Management</h1>
          <p className="debts-subtitle">
            Track outstanding balances, record repayments, and monitor your progress.
          </p>
        </div>

        <button className="debts-primary-button" onClick={openCreate}>
          <Plus size={17} /> Add debt
        </button>
      </header>

      {error && !modal && (
        <div className="debts-alert error">
          <span><AlertCircle size={15} /> {error}</span>
          <button onClick={() => setError('')} aria-label="Dismiss error"><X size={15} /></button>
        </div>
      )}

      {notice && (
        <div className="debts-alert success">
          <span><CheckCircle2 size={15} /> {notice}</span>
          <button onClick={() => setNotice('')} aria-label="Dismiss message"><X size={15} /></button>
        </div>
      )}

      <section className="debts-metrics">
        <article className="debts-metric">
          <div className="debts-metric-top">
            <span className="debts-metric-label">Outstanding balance</span>
            <span className="debts-metric-icon" style={{ background: '#fff0ed', color: '#df6248' }}>
              <Wallet size={19} />
            </span>
          </div>
          <div className="debts-metric-value">
            {money(totals.outstanding, summary?.currency || 'ETB')}
          </div>
          <div className="debts-metric-note">Amount remaining to repay</div>
        </article>

        <article className="debts-metric">
          <div className="debts-metric-top">
            <span className="debts-metric-label">Total principal</span>
            <span className="debts-metric-icon" style={{ background: '#eaf1ff', color: '#2563eb' }}>
              <Landmark size={19} />
            </span>
          </div>
          <div className="debts-metric-value">
            {money(totals.principal, summary?.currency || 'ETB')}
          </div>
          <div className="debts-metric-note">Original amount borrowed</div>
        </article>

        <article className="debts-metric">
          <div className="debts-metric-top">
            <span className="debts-metric-label">Total repaid</span>
            <span className="debts-metric-icon" style={{ background: '#e5f8ef', color: '#059669' }}>
              <TrendingDown size={19} />
            </span>
          </div>
          <div className="debts-metric-value">
            {money(totals.repaid, summary?.currency || 'ETB')}
          </div>
          <div className="debts-metric-note">Principal already repaid</div>
        </article>

        <article className="debts-metric">
          <div className="debts-metric-top">
            <span className="debts-metric-label">Paid debts</span>
            <span className="debts-metric-icon" style={{ background: '#f1edff', color: '#7653d6' }}>
              <CheckCircle2 size={19} />
            </span>
          </div>
          <div className="debts-metric-value">{totals.paid}</div>
          <div className="debts-metric-note">{totals.active} active · {totals.total} total</div>
        </article>
      </section>

      <div className="debts-toolbar">
        <div>
          <h2>Your debts</h2>
          <p className="debts-subtitle">{debts.length} record{debts.length === 1 ? '' : 's'}</p>
        </div>

        <div className="debts-controls">
          <label className="debts-search">
            <Search size={16} color="#8292a7" />
            <input
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search debts..."
            />
          </label>

          <select
            className="debts-filter"
            value={filter}
            onChange={(event) => setFilter(event.target.value)}
            aria-label="Filter debts"
          >
            <option value="all">All debts</option>
            <option value="active">Active</option>
            <option value="paid">Paid</option>
          </select>

          <button
            className="debts-icon-button"
            onClick={loadDebts}
            disabled={loading}
            aria-label="Refresh debts"
            title="Refresh"
          >
            <RefreshCw size={16} />
          </button>
        </div>
      </div>

      {loading ? (
        <div className="debts-loading">
          <RefreshCw size={22} />
          <p>Loading your debts...</p>
        </div>
      ) : filteredDebts.length === 0 ? (
        <div className="debts-empty">
          <div className="debts-empty-icon"><Landmark size={27} /></div>
          <h3>{debts.length ? 'No matching debts' : 'You have no debt records'}</h3>
          <p>
            {debts.length
              ? 'Try another search or filter.'
              : 'Add a debt to start tracking balances and repayments.'}
          </p>
          {!debts.length && (
            <button className="debts-primary-button" onClick={openCreate}>
              <Plus size={16} /> Add your first debt
            </button>
          )}
        </div>
      ) : (
        <section className="debts-grid">
          {filteredDebts.map((debt) => {
            const status = getStatus(debt);
            const paid = status === 'paid';
            const currency = debt.currency || 'ETB';
            const repaymentProgress = getProgress(debt);

            return (
              <article className="debts-card" key={debt.id}>
                <div className="debts-card-top">
                  <div className="debts-title-wrap">
                    <div className="debts-card-icon"><Landmark size={21} /></div>
                    <div>
                      <h3 className="debts-card-title">{debt.name}</h3>
                      <p className="debts-card-subtitle">
                        {Number(debt.interest_rate || 0)}% interest rate
                      </p>
                    </div>
                  </div>

                  <div className="debts-actions">
                    {!paid && (
                      <button
                        className="debts-icon-button"
                        onClick={() => openEdit(debt)}
                        title="Edit debt"
                        aria-label={`Edit ${debt.name}`}
                      >
                        <Pencil size={15} />
                      </button>
                    )}
                    <button
                      className="debts-icon-button"
                      onClick={() => handleDelete(debt)}
                      title="Delete debt"
                      aria-label={`Delete ${debt.name}`}
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>
                </div>

                <div style={{ marginTop: 15 }}>
                  <span className={`debts-status ${paid ? 'paid' : 'active'}`}>
                    {paid ? <CheckCircle2 size={12} /> : <Clock size={12} />}
                    {status}
                  </span>
                </div>

                <div className="debts-progress-area">
                  <div className="debts-progress-labels">
                    <span>Repayment progress</span>
                    <strong>{percent(repaymentProgress)}</strong>
                  </div>
                  <div
                    className="debts-progress-track"
                    role="progressbar"
                    aria-valuenow={repaymentProgress}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-label={`${debt.name} repayment progress`}
                  >
                    <div
                      className="debts-progress-fill"
                      style={{ width: `${repaymentProgress}%` }}
                    />
                  </div>
                </div>

                <div className="debts-stats">
                  <div className="debts-stat">
                    <span>Principal</span>
                    <strong>{money(debt.principal_amount, currency)}</strong>
                  </div>
                  <div className="debts-stat">
                    <span>Repaid</span>
                    <strong>
                      {money(
                        debt.amount_repaid ??
                          Math.max(0, Number(debt.principal_amount || 0) - Number(debt.outstanding_balance || 0)),
                        currency
                      )}
                    </strong>
                  </div>
                  <div className="debts-stat">
                    <span>Outstanding</span>
                    <strong>{money(debt.outstanding_balance, currency)}</strong>
                  </div>
                </div>

                <div className="debts-card-footer">
                  <button className="debts-text-button" onClick={() => viewProgress(debt)}>
                    View details
                  </button>

                  <button
                    className="debts-repay-button"
                    onClick={() => openRepayment(debt)}
                    disabled={paid || Number(debt.outstanding_balance) <= 0}
                  >
                    <ArrowDownToLine size={14} /> Record repayment
                  </button>
                </div>
              </article>
            );
          })}
        </section>
      )}

      {modal === 'debt' && (
        <Modal title={selectedDebt ? 'Edit debt' : 'Add a debt'} onClose={closeModal}>
          {error && <div className="debts-alert error">{error}</div>}

          <form className="debts-form" onSubmit={handleDebtSubmit}>
            <div className="debts-field">
              <label htmlFor="debt-name">Debt name</label>
              <input
                id="debt-name"
                value={form.name}
                onChange={(event) => setForm({ ...form, name: event.target.value })}
                placeholder="e.g. Personal loan"
                maxLength={150}
                required
              />
            </div>

            <div className="debts-form-row">
              <div className="debts-field">
                <label htmlFor="debt-principal">Principal amount</label>
                <input
                  id="debt-principal"
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={form.principal_amount}
                  onChange={(event) => setForm({ ...form, principal_amount: event.target.value })}
                  placeholder="0.00"
                  required
                />
              </div>

              <div className="debts-field">
                <label htmlFor="debt-currency">Currency</label>
                <select
                  id="debt-currency"
                  value={form.currency}
                  onChange={(event) => setForm({ ...form, currency: event.target.value })}
                >
                  {CURRENCIES.map((currency) => (
                    <option key={currency} value={currency}>{currency}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="debts-field">
              <label htmlFor="debt-interest">Annual interest rate (%)</label>
              <input
                id="debt-interest"
                type="number"
                min="0"
                step="0.01"
                value={form.interest_rate}
                onChange={(event) => setForm({ ...form, interest_rate: event.target.value })}
              />
            </div>

            <div className="debts-form-actions">
              <button type="button" className="debts-secondary-button" onClick={closeModal}>
                Cancel
              </button>
              <button type="submit" className="debts-primary-button" disabled={saving}>
                {saving ? 'Saving...' : selectedDebt ? 'Save changes' : 'Create debt'}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {modal === 'repayment' && selectedDebt && (
        <Modal title="Record a repayment" onClose={closeModal}>
          {error && <div className="debts-alert error">{error}</div>}

          <div style={{
            background: '#f0f7ff',
            border: '1px solid #dceafe',
            borderRadius: 12,
            padding: 14,
            marginBottom: 18,
          }}>
            <span className="debts-eyebrow">SELECTED DEBT</span>
            <strong style={{ display: 'block', marginBottom: 5 }}>{selectedDebt.name}</strong>
            <span style={{ color: '#60738b', fontSize: 12 }}>
              Outstanding balance: {money(selectedDebt.outstanding_balance, selectedDebt.currency)}
            </span>
          </div>

          <form className="debts-form" onSubmit={handleRepayment}>
            <div className="debts-field">
              <label htmlFor="repayment-amount">
                Repayment amount ({selectedDebt.currency || 'ETB'})
              </label>
              <input
                id="repayment-amount"
                type="number"
                min="0.01"
                max={selectedDebt.outstanding_balance}
                step="0.01"
                value={repaymentAmount}
                onChange={(event) => setRepaymentAmount(event.target.value)}
                placeholder="Enter amount"
                required
              />
            </div>

            <p style={{ color: '#718198', fontSize: 12, lineHeight: 1.5, margin: 0 }}>
              The repayment is applied directly to the outstanding principal balance.
              It cannot exceed the current outstanding amount.
            </p>

            <div className="debts-form-actions">
              <button type="button" className="debts-secondary-button" onClick={closeModal}>
                Cancel
              </button>
              <button type="submit" className="debts-primary-button" disabled={saving}>
                {saving ? 'Recording...' : 'Record repayment'}
              </button>
            </div>
          </form>
        </Modal>
      )}

      {modal === 'progress' && selectedDebt && (
        <Modal title="Debt progress details" onClose={closeModal}>
          {error && <div className="debts-alert error">{error}</div>}

          {progressLoading ? (
            <div className="debts-loading">
              <RefreshCw size={20} />
              <p>Loading debt progress...</p>
            </div>
          ) : progress ? (
            <div className="debts-progress-detail">
              <div style={{ marginBottom: 5 }}>
                <h3 style={{ margin: '0 0 7px', fontSize: 17 }}>{progress.name || selectedDebt.name}</h3>
                <span className={`debts-status ${progress.is_paid ? 'paid' : 'active'}`}>
                  {progress.status || getStatus(selectedDebt)}
                </span>
              </div>

              <div className="debts-detail-row">
                <span>Principal amount</span>
                <strong>{money(progress.principal_amount, progress.currency)}</strong>
              </div>
              <div className="debts-detail-row">
                <span>Amount repaid</span>
                <strong>{money(progress.amount_repaid, progress.currency)}</strong>
              </div>
              <div className="debts-detail-row">
                <span>Outstanding balance</span>
                <strong>{money(progress.outstanding_balance, progress.currency)}</strong>
              </div>
              <div className="debts-detail-row">
                <span>Repayment progress</span>
                <strong>{percent(progress.repayment_percentage)}</strong>
              </div>
              <div className="debts-detail-row">
                <span>Interest rate</span>
                <strong>{Number(progress.interest_rate || 0)}%</strong>
              </div>

              <div className="debts-progress-track">
                <div
                  className="debts-progress-fill"
                  style={{
                    width: `${Math.min(100, Math.max(0, Number(progress.repayment_percentage) || 0))}%`,
                  }}
                />
              </div>
            </div>
          ) : (
            <p style={{ color: '#718198', fontSize: 13 }}>
              Debt progress details are unavailable.
            </p>
          )}
        </Modal>
      )}
    </main>
  );
}
