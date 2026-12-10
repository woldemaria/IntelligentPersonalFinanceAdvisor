import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  ArrowDownRight,
  ArrowUpRight,
  CalendarDays,
  Check,
  ChevronDown,
  CircleDollarSign,
  Clock,
  Edit3,
  FolderOpen,
  LoaderCircle,
  MoreHorizontal,
  Plus,
  RefreshCw,
  Search,
  Target,
  Trash2,
  Wallet,
  X,
} from 'lucide-react';

import {
  createBudget,
  deleteBudget,
  getBudgetProgress,
  getBudgets,
  getBudgetSummary,
  updateBudget,
} from '../services/budgetService';

import api, { apiErrorMessage } from '../services/api';

const PERIODS = [
  { value: 'daily', label: 'Daily' },
  { value: 'weekly', label: 'Weekly' },
  { value: 'monthly', label: 'Monthly' },
  { value: 'yearly', label: 'Yearly' },
  { value: 'custom', label: 'Custom' },
];

const FILTERS = [
  { value: 'all', label: 'All budgets' },
  { value: 'active', label: 'Active' },
  { value: 'inactive', label: 'Inactive' },
];

const today = () => {
  const date = new Date();
  const offset = date.getTimezoneOffset();
  return new Date(date.getTime() - offset * 60000)
    .toISOString()
    .slice(0, 10);
};

const defaultEndDate = () => {
  const date = new Date();
  date.setDate(date.getDate() + 30);
  const offset = date.getTimezoneOffset();
  return new Date(date.getTime() - offset * 60000)
    .toISOString()
    .slice(0, 10);
};

const initialForm = () => ({
  name: '',
  description: '',
  amount: '',
  category_id: '',
  currency: 'ETB',
  period: 'monthly',
  start_date: today(),
  end_date: defaultEndDate(),
});

function formatCurrency(value, currency = 'ETB') {
  const amount = Number(value ?? 0);

  if (!Number.isFinite(amount)) return '—';

  try {
    return new Intl.NumberFormat('en-ET', {
      style: 'currency',
      currency: currency || 'ETB',
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `${amount.toLocaleString()} ${currency || 'ETB'}`;
  }
}

function formatDate(value) {
  if (!value) return '—';

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) return '—';

  return date.toLocaleDateString('en-ET', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  });
}

function getProgressValue(budget) {
  const allocated = Number(
    budget.allocated_amount ?? budget.budget_amount ?? budget.amount ?? 0
  );
  const spent = Number(budget.spent_amount ?? 0);

  if (allocated <= 0) return 0;

  return Math.min(Math.max((spent / allocated) * 100, 0), 100);
}

function getProgressColor(percentage, exceeded) {
  if (exceeded || percentage >= 100) return '#ef4444';
  if (percentage >= 80) return '#f59e0b';
  return '#10b981';
}

function MetricCard({ icon: Icon, label, value, detail, tone = 'blue' }) {
  return (
    <article className={`budget-metric budget-metric-${tone}`}>
      <div className="budget-metric-top">
        <span className="budget-metric-icon">
          <Icon size={20} />
        </span>
        <span className="budget-metric-label">{label}</span>
      </div>
      <strong className="budget-metric-value">{value}</strong>
      {detail && <span className="budget-metric-detail">{detail}</span>}
    </article>
  );
}

function BudgetModal({
  open,
  editingBudget,
  categories,
  saving,
  onClose,
  onSubmit,
}) {
  const [form, setForm] = useState(initialForm);
  const [formError, setFormError] = useState('');

  useEffect(() => {
    if (!open) return;

    if (editingBudget) {
      setForm({
        name: editingBudget.name ?? '',
        description: editingBudget.description ?? '',
        amount: editingBudget.amount ?? '',
        category_id: editingBudget.category_id
          ? String(editingBudget.category_id)
          : '',
        currency: editingBudget.currency ?? 'ETB',
        period: editingBudget.period ?? 'monthly',
        start_date: editingBudget.start_date
          ? String(editingBudget.start_date).slice(0, 10)
          : today(),
        end_date: editingBudget.end_date
          ? String(editingBudget.end_date).slice(0, 10)
          : defaultEndDate(),
      });
    } else {
      setForm(initialForm());
    }

    setFormError('');
  }, [open, editingBudget]);

  if (!open) return null;

  const updateField = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setFormError('');

    if (!form.name.trim()) {
      setFormError('Please enter a budget name.');
      return;
    }

    if (!Number.isFinite(Number(form.amount)) || Number(form.amount) <= 0) {
      setFormError('Enter a valid budget amount greater than zero.');
      return;
    }

    if (!form.start_date || !form.end_date) {
      setFormError('Please select both start and end dates.');
      return;
    }

    if (form.end_date < form.start_date) {
      setFormError('The end date cannot be earlier than the start date.');
      return;
    }

    const payload = {
      name: form.name.trim(),
      description: form.description.trim() || null,
      amount: Number(form.amount),
      currency: form.currency,
      period: form.period,
      start_date: form.start_date,
      end_date: form.end_date,
    };

    if (form.category_id) {
      payload.category_id = Number(form.category_id);
    }

    try {
      await onSubmit(payload);
    } catch (error) {
      setFormError(apiErrorMessage(error));
    }
  };

  return (
    <div
      className="budget-modal-overlay"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !saving) onClose();
      }}
    >
      <section
        className="budget-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="budget-modal-title"
      >
        <div className="budget-modal-header">
          <div>
            <span className="budget-eyebrow">
              {editingBudget ? 'UPDATE YOUR PLAN' : 'PLAN YOUR SPENDING'}
            </span>
            <h2 id="budget-modal-title">
              {editingBudget ? 'Edit budget' : 'Create a budget'}
            </h2>
            <p>Set a spending limit and track your progress.</p>
          </div>
          <button
            type="button"
            className="budget-icon-button"
            onClick={onClose}
            disabled={saving}
            aria-label="Close dialog"
          >
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="budget-form">
          <label className="budget-field">
            <span>Budget name *</span>
            <input
              value={form.name}
              onChange={(event) => updateField('name', event.target.value)}
              placeholder="e.g. Monthly groceries"
              maxLength={150}
              required
            />
          </label>

          <div className="budget-form-grid">
            <label className="budget-field">
              <span>Amount *</span>
              <input
                type="number"
                min="0.01"
                step="0.01"
                value={form.amount}
                onChange={(event) => updateField('amount', event.target.value)}
                placeholder="0.00"
                required
              />
            </label>

            <label className="budget-field">
              <span>Currency</span>
              <select
                value={form.currency}
                onChange={(event) => updateField('currency', event.target.value)}
              >
                <option value="ETB">ETB — Ethiopian Birr</option>
                <option value="USD">USD — US Dollar</option>
                <option value="EUR">EUR — Euro</option>
                <option value="GBP">GBP — British Pound</option>
              </select>
            </label>
          </div>

          <div className="budget-form-grid">
            <label className="budget-field">
              <span>Category</span>
              <select
                value={form.category_id}
                onChange={(event) =>
                  updateField('category_id', event.target.value)
                }
              >
                <option value="">No category</option>
                {categories.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </label>

            <label className="budget-field">
              <span>Budget period</span>
              <select
                value={form.period}
                onChange={(event) => updateField('period', event.target.value)}
              >
                {PERIODS.map((period) => (
                  <option key={period.value} value={period.value}>
                    {period.label}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <div className="budget-form-grid">
            <label className="budget-field">
              <span>Start date *</span>
              <input
                type="date"
                value={form.start_date}
                onChange={(event) =>
                  updateField('start_date', event.target.value)
                }
                required
              />
            </label>

            <label className="budget-field">
              <span>End date *</span>
              <input
                type="date"
                value={form.end_date}
                min={form.start_date}
                onChange={(event) =>
                  updateField('end_date', event.target.value)
                }
                required
              />
            </label>
          </div>

          <label className="budget-field">
            <span>Description</span>
            <textarea
              value={form.description}
              onChange={(event) =>
                updateField('description', event.target.value)
              }
              placeholder="Add notes about this budget..."
              rows={3}
              maxLength={2000}
            />
          </label>

          {formError && (
            <div className="budget-form-error" role="alert">
              <AlertCircle size={17} />
              {formError}
            </div>
          )}

          <div className="budget-modal-actions">
            <button
              type="button"
              className="budget-button budget-button-secondary"
              onClick={onClose}
              disabled={saving}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="budget-button budget-button-primary"
              disabled={saving}
            >
              {saving ? (
                <LoaderCircle size={17} className="budget-spin" />
              ) : (
                <Check size={17} />
              )}
              {saving
                ? 'Saving...'
                : editingBudget
                  ? 'Save changes'
                  : 'Create budget'}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}

export default function Budgets() {
  const [budgets, setBudgets] = useState([]);
  const [summary, setSummary] = useState(null);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [modalOpen, setModalOpen] = useState(false);
  const [editingBudget, setEditingBudget] = useState(null);
  const [expandedBudget, setExpandedBudget] = useState(null);
  const [progressData, setProgressData] = useState({});
  const [progressLoading, setProgressLoading] = useState(null);
  const [actionLoading, setActionLoading] = useState(null);

  const loadBudgets = useCallback(async (showLoader = true) => {
    if (showLoader) setLoading(true);

    setError('');

    try {
      const [budgetResponse, summaryResponse] = await Promise.all([
        getBudgets({ active_only: false, skip: 0, limit: 100 }),
        getBudgetSummary(),
      ]);

      const items = Array.isArray(budgetResponse)
        ? budgetResponse
        : budgetResponse?.items ?? budgetResponse?.budgets ?? [];

      setBudgets(Array.isArray(items) ? items : []);
      setSummary(summaryResponse ?? null);
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to load your budgets.');
    } finally {
      setLoading(false);
    }
  }, []);

  const loadCategories = useCallback(async () => {
    try {
      const response = await api.get('/categories/', {
        params: {
          category_type: 'expense',
          active_only: true,
          include_defaults: true,
          limit: 500,
        },
      });

      const items = Array.isArray(response.data)
        ? response.data
        : response.data?.items ?? response.data?.categories ?? [];

      setCategories(Array.isArray(items) ? items : []);
    } catch {
      setCategories([]);
    }
  }, []);

  useEffect(() => {
    loadBudgets();
    loadCategories();
  }, [loadBudgets, loadCategories]);

  const filteredBudgets = useMemo(() => {
    const query = search.trim().toLowerCase();

    return budgets.filter((budget) => {
      const isActive = budget.is_active !== false;

      if (filter === 'active' && !isActive) return false;
      if (filter === 'inactive' && isActive) return false;

      if (!query) return true;

      return (
        String(budget.name ?? '').toLowerCase().includes(query) ||
        String(budget.description ?? '').toLowerCase().includes(query)
      );
    });
  }, [budgets, filter, search]);

  const openCreateModal = () => {
    setEditingBudget(null);
    setModalOpen(true);
  };

  const openEditModal = (budget) => {
    setEditingBudget(budget);
    setModalOpen(true);
  };

  const handleSaveBudget = async (payload) => {
    setSaving(true);
    setNotice('');

    try {
      if (editingBudget) {
        await updateBudget(editingBudget.id, payload);
        setNotice('Budget updated successfully.');
      } else {
        await createBudget(payload);
        setNotice('Budget created successfully.');
      }

      setModalOpen(false);
      setEditingBudget(null);
      await loadBudgets(false);
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async (budget) => {
    const confirmed = window.confirm(
      `Delete "${budget.name}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    setActionLoading(budget.id);
    setNotice('');
    setError('');

    try {
      await deleteBudget(budget.id);
      setNotice('Budget deleted successfully.');
      setBudgets((current) =>
        current.filter((item) => item.id !== budget.id)
      );
      await loadBudgets(false);
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to delete this budget.');
    } finally {
      setActionLoading(null);
    }
  };

  const handleToggleStatus = async (budget) => {
    setActionLoading(budget.id);
    setNotice('');
    setError('');

    try {
      await updateBudget(budget.id, {
        is_active: !budget.is_active,
      });

      setNotice(
        budget.is_active
          ? 'Budget deactivated.'
          : 'Budget activated.'
      );

      await loadBudgets(false);
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to update budget status.');
    } finally {
      setActionLoading(null);
    }
  };

  const handleProgress = async (budget) => {
    if (expandedBudget === budget.id) {
      setExpandedBudget(null);
      return;
    }

    setExpandedBudget(budget.id);

    if (progressData[budget.id]) return;

    setProgressLoading(budget.id);

    try {
      const result = await getBudgetProgress(budget.id);
      setProgressData((current) => ({
        ...current,
        [budget.id]: result,
      }));
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to load budget progress.');
      setExpandedBudget(null);
    } finally {
      setProgressLoading(null);
    }
  };

  const totalBudget =
    summary?.total_budget ??
    budgets.reduce((total, item) => total + Number(item.amount ?? 0), 0);

  const totalSpent =
    summary?.total_spent ??
    budgets.reduce((total, item) => total + Number(item.spent_amount ?? 0), 0);

  const totalRemaining =
    summary?.total_remaining ?? Number(totalBudget) - Number(totalSpent);

  const activeCount = budgets.filter(
    (budget) => budget.is_active !== false
  ).length;

  const currency = summary?.currency || 'ETB';

  return (
    <main className="budgets-page">
      <style>{`
        .budgets-page {
          --budget-ink: #14243b;
          --budget-muted: #718096;
          --budget-border: #e8edf4;
          --budget-blue: #2563eb;
          --budget-green: #059669;
          color: var(--budget-ink);
          width: 100%;
          max-width: 1440px;
          margin: 0 auto;
          padding: 28px;
        }
        .budgets-page * { box-sizing: border-box; }
        .budget-page-header {
          display: flex; justify-content: space-between; align-items: flex-start;
          gap: 20px; margin-bottom: 26px;
        }
        .budget-eyebrow {
          display: block; color: #2563eb; font-size: 10px;
          font-weight: 800; letter-spacing: 1.5px; margin-bottom: 8px;
        }
        .budget-page-header h1 {
          margin: 0; font-size: clamp(25px, 3vw, 34px);
          font-weight: 800; letter-spacing: -1.2px;
        }
        .budget-page-header p {
          color: var(--budget-muted); margin: 8px 0 0; font-size: 14px;
        }
        .budget-button {
          display: inline-flex; justify-content: center; align-items: center;
          gap: 9px; border: 1px solid transparent; border-radius: 11px;
          padding: 11px 16px; font-size: 13px; font-weight: 700;
          cursor: pointer; transition: .2s ease; white-space: nowrap;
        }
        .budget-button:disabled { opacity: .6; cursor: not-allowed; }
        .budget-button-primary {
          color: white; background: linear-gradient(135deg,#2563eb,#0d9488);
          box-shadow: 0 7px 18px #2563eb25;
        }
        .budget-button-primary:hover:not(:disabled) {
          transform: translateY(-1px); box-shadow: 0 10px 22px #2563eb35;
        }
        .budget-button-secondary {
          background: white; border-color: var(--budget-border); color: #475569;
        }
        .budget-button-secondary:hover { background: #f8fafc; }
        .budget-metrics {
          display: grid; grid-template-columns: repeat(4,minmax(0,1fr));
          gap: 15px; margin-bottom: 27px;
        }
        .budget-metric {
          background: white; border: 1px solid var(--budget-border);
          border-radius: 16px; padding: 18px; min-width: 0;
          box-shadow: 0 4px 16px #0f172a06;
        }
        .budget-metric-top {
          display: flex; align-items: center; gap: 10px;
          color: var(--budget-muted); font-size: 12px; font-weight: 600;
        }
        .budget-metric-icon {
          display: grid; place-items: center; width: 38px; height: 38px;
          border-radius: 12px; background: #eff6ff; color: #2563eb;
        }
        .budget-metric-green .budget-metric-icon { background: #ecfdf5; color: #059669; }
        .budget-metric-orange .budget-metric-icon { background: #fff7ed; color: #ea580c; }
        .budget-metric-purple .budget-metric-icon { background: #f5f3ff; color: #7c3aed; }
        .budget-metric-value {
          display: block; margin-top: 15px; font-size: clamp(19px,2vw,25px);
          letter-spacing: -.7px; overflow-wrap: anywhere;
        }
        .budget-metric-detail { display: block; color: #94a3b8; font-size: 11px; margin-top: 5px; }
        .budget-toolbar {
          display: flex; justify-content: space-between; align-items: center;
          flex-wrap: wrap; gap: 13px; margin-bottom: 17px;
        }
        .budget-toolbar h2 { font-size: 17px; margin: 0; font-weight: 800; }
        .budget-toolbar-left { display: flex; align-items: center; gap: 12px; }
        .budget-count { color: #94a3b8; font-size: 12px; }
        .budget-toolbar-right { display: flex; align-items: center; gap: 10px; }
        .budget-search {
          display: flex; align-items: center; gap: 9px; padding: 0 12px;
          height: 40px; border: 1px solid var(--budget-border);
          border-radius: 10px; background: white; color: #94a3b8;
        }
        .budget-search input {
          border: 0; outline: 0; background: transparent; width: 175px;
          color: var(--budget-ink); font-size: 12px;
        }
        .budget-filters {
          display: flex; gap: 4px; padding: 4px; border-radius: 10px;
          background: #f1f5f9;
        }
        .budget-filter {
          border: 0; background: transparent; border-radius: 7px;
          padding: 8px 11px; color: #64748b; font-size: 11px;
          font-weight: 700; cursor: pointer;
        }
        .budget-filter.active { background: white; color: #1d4ed8; box-shadow: 0 1px 4px #0f172a12; }
        .budget-list { display: grid; gap: 13px; }
        .budget-card {
          background: white; border: 1px solid var(--budget-border);
          border-radius: 16px; padding: 19px 20px;
          box-shadow: 0 4px 16px #0f172a05; transition: .2s ease;
        }
        .budget-card:hover { border-color: #cbdcf7; box-shadow: 0 8px 24px #0f172a09; }
        .budget-card-top {
          display: flex; align-items: flex-start; justify-content: space-between; gap: 14px;
        }
        .budget-card-heading { display: flex; align-items: center; gap: 12px; min-width: 0; }
        .budget-card-icon {
          width: 43px; height: 43px; flex-shrink: 0; display: grid;
          place-items: center; border-radius: 13px; color: #2563eb; background: #eff6ff;
        }
        .budget-card-title { min-width: 0; }
        .budget-card-title h3 {
          margin: 0; font-size: 15px; font-weight: 800;
          overflow-wrap: anywhere;
        }
        .budget-card-title p { margin: 5px 0 0; font-size: 11px; color: #94a3b8; }
        .budget-status {
          display: inline-flex; align-items: center; gap: 5px;
          padding: 5px 9px; border-radius: 20px; font-size: 10px; font-weight: 800;
          white-space: nowrap;
        }
        .budget-status-active { background: #ecfdf5; color: #059669; }
        .budget-status-inactive { background: #f1f5f9; color: #64748b; }
        .budget-card-stats {
          display: grid; grid-template-columns: repeat(3,minmax(0,1fr));
          gap: 15px; margin: 21px 0 16px;
        }
        .budget-card-stat span {
          display: block; color: #94a3b8; font-size: 10px; margin-bottom: 6px;
        }
        .budget-card-stat strong { font-size: 14px; font-weight: 800; overflow-wrap: anywhere; }
        .budget-progress-track {
          height: 8px; background: #eef2f7; border-radius: 20px; overflow: hidden;
        }
        .budget-progress-fill {
          height: 100%; border-radius: inherit; transition: width .35s ease;
        }
        .budget-progress-meta {
          display: flex; justify-content: space-between; gap: 10px;
          color: #94a3b8; font-size: 10px; margin-top: 8px;
        }
        .budget-card-footer {
          display: flex; justify-content: space-between; align-items: center;
          gap: 10px; margin-top: 16px; padding-top: 13px;
          border-top: 1px solid #f1f5f9;
        }
        .budget-card-footer small { color: #94a3b8; font-size: 10px; }
        .budget-card-actions { display: flex; gap: 6px; align-items: center; }
        .budget-text-action {
          display: inline-flex; align-items: center; gap: 5px;
          border: 0; background: transparent; color: #2563eb;
          padding: 7px; border-radius: 7px; cursor: pointer;
          font-size: 11px; font-weight: 700;
        }
        .budget-text-action:hover { background: #eff6ff; }
        .budget-text-action.danger { color: #dc2626; }
        .budget-text-action.danger:hover { background: #fef2f2; }
        .budget-expanded {
          margin-top: 15px; padding: 15px; border-radius: 12px;
          background: #f8fafc; border: 1px solid #edf2f7;
        }
        .budget-expanded h4 { margin: 0 0 12px; font-size: 12px; }
        .budget-expanded-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 12px; }
        .budget-expanded-grid span { display: block; color: #94a3b8; font-size: 10px; margin-bottom: 5px; }
        .budget-expanded-grid strong { font-size: 13px; }
        .budget-alert {
          display: flex; align-items: center; gap: 9px; padding: 12px 14px;
          border-radius: 10px; margin-bottom: 16px; font-size: 12px;
        }
        .budget-alert-error { color: #b91c1c; background: #fef2f2; border: 1px solid #fecaca; }
        .budget-alert-success { color: #047857; background: #ecfdf5; border: 1px solid #a7f3d0; }
        .budget-empty, .budget-loading {
          padding: 55px 20px; text-align: center; background: white;
          border: 1px dashed #dbe3ee; border-radius: 16px;
        }
        .budget-empty-icon {
          width: 54px; height: 54px; display: grid; place-items: center;
          margin: 0 auto 14px; border-radius: 16px; color: #2563eb; background: #eff6ff;
        }
        .budget-empty h3 { margin: 0 0 7px; font-size: 16px; }
        .budget-empty p { color: #94a3b8; font-size: 12px; margin: 0 0 17px; }
        .budget-loading { color: #64748b; font-size: 13px; }
        .budget-loading svg { animation: budget-spin 1s linear infinite; }
        .budget-modal-overlay {
          position: fixed; inset: 0; z-index: 1000; display: flex;
          justify-content: center; align-items: center; padding: 18px;
          background: #0f172a88; backdrop-filter: blur(5px);
        }
        .budget-modal {
          width: 100%; max-width: 590px; max-height: 92vh; overflow-y: auto;
          background: white; border-radius: 19px; padding: 25px;
          box-shadow: 0 24px 80px #0f172a35;
        }
        .budget-modal-header {
          display: flex; justify-content: space-between; align-items: flex-start;
          gap: 15px; margin-bottom: 22px;
        }
        .budget-modal-header h2 { margin: 0; font-size: 22px; letter-spacing: -.5px; }
        .budget-modal-header p { margin: 6px 0 0; color: #94a3b8; font-size: 12px; }
        .budget-icon-button {
          display: grid; place-items: center; width: 35px; height: 35px;
          border: 0; border-radius: 9px; color: #64748b; background: #f1f5f9; cursor: pointer;
        }
        .budget-form { display: grid; gap: 15px; }
        .budget-form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 13px; }
        .budget-field { display: grid; gap: 7px; min-width: 0; }
        .budget-field span { color: #475569; font-size: 11px; font-weight: 700; }
        .budget-field input, .budget-field select, .budget-field textarea {
          width: 100%; min-width: 0; padding: 11px 12px; border: 1px solid #e2e8f0;
          border-radius: 9px; outline: none; background: white; color: #14243b;
          font: inherit; font-size: 12px;
        }
        .budget-field input:focus, .budget-field select:focus, .budget-field textarea:focus {
          border-color: #60a5fa; box-shadow: 0 0 0 3px #dbeafe;
        }
        .budget-field textarea { resize: vertical; }
        .budget-form-error {
          display: flex; align-items: center; gap: 8px; color: #b91c1c;
          background: #fef2f2; border-radius: 8px; padding: 10px; font-size: 11px;
        }
        .budget-modal-actions { display: flex; justify-content: flex-end; gap: 9px; margin-top: 5px; }
        .budget-spin { animation: budget-spin 1s linear infinite; }
        @keyframes budget-spin { to { transform: rotate(360deg); } }
        @media (max-width: 950px) {
          .budget-metrics { grid-template-columns: repeat(2,minmax(0,1fr)); }
        }
        @media (max-width: 650px) {
          .budgets-page { padding: 18px 13px; }
          .budget-page-header { flex-direction: column; }
          .budget-page-header > button { width: 100%; }
          .budget-toolbar { align-items: flex-start; flex-direction: column; }
          .budget-toolbar-right { width: 100%; flex-wrap: wrap; }
          .budget-search { flex: 1; }
          .budget-search input { width: 100%; }
          .budget-filters { width: 100%; justify-content: space-between; }
          .budget-filter { flex: 1; padding-inline: 5px; }
          .budget-card { padding: 15px; }
          .budget-card-stats { gap: 8px; }
          .budget-card-stat strong { font-size: 12px; }
          .budget-card-footer { align-items: flex-start; flex-direction: column; }
          .budget-card-actions { flex-wrap: wrap; }
        }
        @media (max-width: 420px) {
          .budget-metrics { gap: 9px; }
          .budget-metric { padding: 13px; }
          .budget-metric-top { gap: 7px; font-size: 10px; }
          .budget-metric-icon { width: 32px; height: 32px; }
          .budget-metric-value { font-size: 17px; }
          .budget-form-grid { grid-template-columns: 1fr; }
          .budget-expanded-grid { grid-template-columns: 1fr; }
          .budget-card-stats { grid-template-columns: 1fr 1fr; }
        }
      `}</style>

      <header className="budget-page-header">
        <div>
          <span className="budget-eyebrow">FINANCIAL PLANNING</span>
          <h1>My Budgets</h1>
          <p>Plan your spending, monitor limits, and stay in control.</p>
        </div>

        <button
          type="button"
          className="budget-button budget-button-primary"
          onClick={openCreateModal}
        >
          <Plus size={18} />
          Create budget
        </button>
      </header>

      {error && (
        <div className="budget-alert budget-alert-error" role="alert">
          <AlertCircle size={17} />
          <span>{error}</span>
          <button
            type="button"
            className="budget-text-action danger"
            onClick={() => setError('')}
          >
            Dismiss
          </button>
        </div>
      )}

      {notice && (
        <div className="budget-alert budget-alert-success" role="status">
          <Check size={17} />
          <span>{notice}</span>
          <button
            type="button"
            className="budget-text-action"
            onClick={() => setNotice('')}
          >
            Dismiss
          </button>
        </div>
      )}

      <section className="budget-metrics" aria-label="Budget overview">
        <MetricCard
          icon={Wallet}
          label="Total allocated"
          value={formatCurrency(totalBudget, currency)}
          detail={`${budgets.length} budgets created`}
          tone="blue"
        />
        <MetricCard
          icon={ArrowDownRight}
          label="Total spent"
          value={formatCurrency(totalSpent, currency)}
          detail="Recorded budget spending"
          tone="orange"
        />
        <MetricCard
          icon={CircleDollarSign}
          label="Remaining balance"
          value={formatCurrency(totalRemaining, currency)}
          detail="Available across your budgets"
          tone="green"
        />
        <MetricCard
          icon={Target}
          label="Active budgets"
          value={String(summary?.total_budgets ?? activeCount)}
          detail={`${summary?.exceeded_budgets ?? 0} exceeded budgets`}
          tone="purple"
        />
      </section>

      <section>
        <div className="budget-toolbar">
          <div className="budget-toolbar-left">
            <h2>Your budgets</h2>
            <span className="budget-count">
              {filteredBudgets.length} shown
            </span>
          </div>

          <div className="budget-toolbar-right">
            <label className="budget-search">
              <Search size={16} />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search budgets..."
                aria-label="Search budgets"
              />
            </label>

            <div className="budget-filters" aria-label="Filter budgets">
              {FILTERS.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  className={`budget-filter ${filter === item.value ? 'active' : ''}`}
                  onClick={() => setFilter(item.value)}
                >
                  {item.label}
                </button>
              ))}
            </div>

            <button
              type="button"
              className="budget-icon-button"
              onClick={() => loadBudgets()}
              disabled={loading}
              aria-label="Refresh budgets"
              title="Refresh budgets"
            >
              <RefreshCw size={17} />
            </button>
          </div>
        </div>

        {loading ? (
          <div className="budget-loading">
            <LoaderCircle size={22} />
            <p>Loading your budgets...</p>
          </div>
        ) : filteredBudgets.length === 0 ? (
          <div className="budget-empty">
            <div className="budget-empty-icon">
              <FolderOpen size={25} />
            </div>
            <h3>
              {search || filter !== 'all'
                ? 'No matching budgets'
                : 'Start planning your spending'}
            </h3>
            <p>
              {search || filter !== 'all'
                ? 'Try changing your search or filter.'
                : 'Create your first budget to start tracking your expenses.'}
            </p>
            {!search && filter === 'all' && (
              <button
                type="button"
                className="budget-button budget-button-primary"
                onClick={openCreateModal}
              >
                <Plus size={17} />
                Create your first budget
              </button>
            )}
          </div>
        ) : (
          <div className="budget-list">
            {filteredBudgets.map((budget) => {
              const spent = Number(budget.spent_amount ?? 0);
              const allocated = Number(
                budget.allocated_amount ?? budget.budget_amount ?? budget.amount ?? 0
              );
              const remaining = Math.max(allocated - spent, 0);
              const percentage = getProgressValue(budget);
              const exceeded = spent > allocated && allocated > 0;
              const color = getProgressColor(percentage, exceeded);
              const isActive = budget.is_active !== false;
              const progress = progressData[budget.id];

              return (
                <article className="budget-card" key={budget.id}>
                  <div className="budget-card-top">
                    <div className="budget-card-heading">
                      <div className="budget-card-icon">
                        <Wallet size={21} />
                      </div>
                      <div className="budget-card-title">
                        <h3>{budget.name}</h3>
                        <p>
                          {budget.period
                            ? `${budget.period.charAt(0).toUpperCase()}${budget.period.slice(1)} budget`
                            : 'Budget'}
                          {' · '}
                          {formatDate(budget.start_date)}
                          {' – '}
                          {formatDate(budget.end_date)}
                        </p>
                      </div>
                    </div>

                    <span
                      className={`budget-status ${
                        isActive
                          ? 'budget-status-active'
                          : 'budget-status-inactive'
                      }`}
                    >
                      <span>●</span>
                      {isActive ? 'Active' : 'Inactive'}
                    </span>
                  </div>

                  <div className="budget-card-stats">
                    <div className="budget-card-stat">
                      <span>Allocated</span>
                      <strong>
                        {formatCurrency(allocated, budget.currency)}
                      </strong>
                    </div>
                    <div className="budget-card-stat">
                      <span>Spent</span>
                      <strong>
                        {formatCurrency(spent, budget.currency)}
                      </strong>
                    </div>
                    <div className="budget-card-stat">
                      <span>{exceeded ? 'Over budget' : 'Remaining'}</span>
                      <strong style={{ color: exceeded ? '#dc2626' : '#059669' }}>
                        {formatCurrency(
                          exceeded ? spent - allocated : remaining,
                          budget.currency
                        )}
                      </strong>
                    </div>
                  </div>

                  <div
                    className="budget-progress-track"
                    role="progressbar"
                    aria-label={`${budget.name} spending progress`}
                    aria-valuenow={Math.round(percentage)}
                    aria-valuemin={0}
                    aria-valuemax={100}
                  >
                    <div
                      className="budget-progress-fill"
                      style={{
                        width: `${percentage}%`,
                        background: color,
                      }}
                    />
                  </div>

                  <div className="budget-progress-meta">
                    <span>{percentage.toFixed(1)}% used</span>
                    <span>
                      {exceeded
                        ? 'Budget exceeded'
                        : `${formatCurrency(remaining, budget.currency)} left`}
                    </span>
                  </div>

                  <div className="budget-card-footer">
                    <small>
                      <CalendarDays
                        size={12}
                        style={{ verticalAlign: 'middle', marginRight: 5 }}
                      />
                      Ends {formatDate(budget.end_date)}
                    </small>

                    <div className="budget-card-actions">
                      <button
                        type="button"
                        className="budget-text-action"
                        onClick={() => handleProgress(budget)}
                      >
                        {progressLoading === budget.id ? (
                          <LoaderCircle size={14} className="budget-spin" />
                        ) : (
                          <ChevronDown
                            size={14}
                            style={{
                              transform:
                                expandedBudget === budget.id
                                  ? 'rotate(180deg)'
                                  : 'none',
                              transition: '.2s',
                            }}
                          />
                        )}
                        {expandedBudget === budget.id
                          ? 'Hide details'
                          : 'Progress'}
                      </button>

                      <button
                        type="button"
                        className="budget-text-action"
                        onClick={() => openEditModal(budget)}
                      >
                        <Edit3 size={14} />
                        Edit
                      </button>

                      <button
                        type="button"
                        className="budget-text-action"
                        onClick={() => handleToggleStatus(budget)}
                        disabled={actionLoading === budget.id}
                      >
                        {isActive ? 'Deactivate' : 'Activate'}
                      </button>

                      <button
                        type="button"
                        className="budget-text-action danger"
                        onClick={() => handleDelete(budget)}
                        disabled={actionLoading === budget.id}
                        aria-label={`Delete ${budget.name}`}
                      >
                        {actionLoading === budget.id ? (
                          <LoaderCircle size={14} className="budget-spin" />
                        ) : (
                          <Trash2 size={14} />
                        )}
                        Delete
                      </button>
                    </div>
                  </div>

                  {expandedBudget === budget.id && (
                    <div className="budget-expanded">
                      <h4>Budget progress details</h4>

                      {progress ? (
                        <div className="budget-expanded-grid">
                          <div>
                            <span>Allocated amount</span>
                            <strong>
                              {formatCurrency(
                                progress.allocated_amount ??
                                  progress.budget_amount ??
                                  allocated,
                                progress.currency || budget.currency
                              )}
                            </strong>
                          </div>
                          <div>
                            <span>Total spent</span>
                            <strong>
                              {formatCurrency(
                                progress.spent_amount ?? spent,
                                progress.currency || budget.currency
                              )}
                            </strong>
                          </div>
                          <div>
                            <span>Remaining amount</span>
                            <strong>
                              {formatCurrency(
                                progress.remaining_amount ?? remaining,
                                progress.currency || budget.currency
                              )}
                            </strong>
                          </div>
                        </div>
                      ) : (
                        <span style={{ color: '#94a3b8', fontSize: 11 }}>
                          Loading progress details...
                        </span>
                      )}

                      {budget.description && (
                        <p
                          style={{
                            margin: '13px 0 0',
                            color: '#64748b',
                            fontSize: 11,
                          }}
                        >
                          {budget.description}
                        </p>
                      )}
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        )}
      </section>

      <BudgetModal
        open={modalOpen}
        editingBudget={editingBudget}
        categories={categories}
        saving={saving}
        onClose={() => {
          if (!saving) setModalOpen(false);
        }}
        onSubmit={handleSaveBudget}
      />
    </main>
  );
}
