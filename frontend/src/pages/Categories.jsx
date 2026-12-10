import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  AlertCircle,
  ArrowDownLeft,
  ArrowUpRight,
  Check,
  Edit3,
  FolderOpen,
  LoaderCircle,
  Plus,
  RefreshCw,
  Search,
  Tag,
  Trash2,
  X,
} from 'lucide-react';

import api, { apiErrorMessage } from '../services/api';

const EMPTY_FORM = {
  name: '',
  category_type: 'expense',
  description: '',
  icon: '',
  color: '#2563eb',
};

const COLORS = [
  '#2563eb',
  '#0891b2',
  '#059669',
  '#16a34a',
  '#ca8a04',
  '#ea580c',
  '#dc2626',
  '#db2777',
  '#9333ea',
  '#64748b',
];

const FILTERS = [
  { value: 'all', label: 'All categories' },
  { value: 'expense', label: 'Expenses' },
  { value: 'income', label: 'Income' },
];

function CategoryModal({
  open,
  category,
  saving,
  onClose,
  onSubmit,
}) {
  const [form, setForm] = useState(EMPTY_FORM);
  const [formError, setFormError] = useState('');

  useEffect(() => {
    if (!open) return;

    setForm(
      category
        ? {
            name: category.name ?? '',
            category_type: category.category_type ?? 'expense',
            description: category.description ?? '',
            icon: category.icon ?? '',
            color: category.color ?? '#2563eb',
          }
        : EMPTY_FORM
    );

    setFormError('');
  }, [open, category]);

  if (!open) return null;

  const update = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const submit = async (event) => {
    event.preventDefault();
    setFormError('');

    if (!form.name.trim()) {
      setFormError('Category name is required.');
      return;
    }

    try {
      await onSubmit({
        name: form.name.trim(),
        category_type: form.category_type,
        description: form.description.trim() || null,
        icon: form.icon.trim() || null,
        color: form.color,
      });
    } catch (error) {
      setFormError(apiErrorMessage(error));
    }
  };

  return (
    <div
      className="category-overlay"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !saving) onClose();
      }}
    >
      <section
        className="category-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="category-modal-title"
      >
        <div className="category-modal-header">
          <div>
            <span className="category-eyebrow">
              CATEGORY MANAGEMENT
            </span>
            <h2 id="category-modal-title">
              {category ? 'Edit category' : 'Create category'}
            </h2>
            <p>Organize your income and expenses.</p>
          </div>

          <button
            type="button"
            className="category-icon-button"
            onClick={onClose}
            disabled={saving}
            aria-label="Close"
          >
            <X size={19} />
          </button>
        </div>

        <form className="category-form" onSubmit={submit}>
          <label className="category-field">
            <span>Category name *</span>
            <input
              value={form.name}
              onChange={(event) => update('name', event.target.value)}
              placeholder="e.g. Groceries"
              maxLength={100}
              required
            />
          </label>

          <label className="category-field">
            <span>Category type *</span>
            <select
              value={form.category_type}
              onChange={(event) =>
                update('category_type', event.target.value)
              }
              disabled={Boolean(category?.is_default)}
            >
              <option value="expense">Expense</option>
              <option value="income">Income</option>
            </select>
            {category?.is_default && (
              <small>Default category type cannot be changed.</small>
            )}
          </label>

          <label className="category-field">
            <span>Description</span>
            <textarea
              rows={3}
              maxLength={500}
              value={form.description}
              onChange={(event) =>
                update('description', event.target.value)
              }
              placeholder="Describe this category..."
            />
          </label>

          <label className="category-field">
            <span>Icon name (optional)</span>
            <input
              value={form.icon}
              onChange={(event) => update('icon', event.target.value)}
              placeholder="e.g. shopping-cart"
            />
            <small>
              Enter an icon identifier if your backend supports one.
            </small>
          </label>

          <div className="category-field">
            <span>Category color</span>
            <div className="category-colors">
              {COLORS.map((color) => (
                <button
                  key={color}
                  type="button"
                  className={`category-color ${
                    form.color === color ? 'selected' : ''
                  }`}
                  style={{ backgroundColor: color }}
                  onClick={() => update('color', color)}
                  aria-label={`Choose ${color}`}
                  aria-pressed={form.color === color}
                />
              ))}
            </div>
          </div>

          <div className="category-preview">
            <span
              className="category-preview-icon"
              style={{ backgroundColor: `${form.color}18`, color: form.color }}
            >
              <Tag size={19} />
            </span>
            <div>
              <strong>{form.name || 'Category preview'}</strong>
              <small>
                {form.category_type === 'income' ? 'Income' : 'Expense'}
              </small>
            </div>
          </div>

          {formError && (
            <div className="category-error" role="alert">
              <AlertCircle size={16} />
              {formError}
            </div>
          )}

          <div className="category-modal-actions">
            <button
              type="button"
              className="category-button category-secondary"
              onClick={onClose}
              disabled={saving}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="category-button category-primary"
              disabled={saving}
            >
              {saving ? (
                <LoaderCircle size={16} className="category-spin" />
              ) : (
                <Check size={16} />
              )}
              {saving ? 'Saving...' : category ? 'Save changes' : 'Create category'}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}

export default function Categories() {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [actionLoading, setActionLoading] = useState(null);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('all');
  const [showInactive, setShowInactive] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);

  const loadCategories = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const response = await api.get('/categories/', {
        params: {
          active_only: !showInactive,
          include_defaults: true,
          limit: 500,
        },
      });

      const data = response.data;
      const items = Array.isArray(data)
        ? data
        : data?.items ?? data?.categories ?? [];

      setCategories(Array.isArray(items) ? items : []);
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to load categories.');
    } finally {
      setLoading(false);
    }
  }, [showInactive]);

  useEffect(() => {
    loadCategories();
  }, [loadCategories]);

  const filteredCategories = useMemo(() => {
    const query = search.trim().toLowerCase();

    return categories.filter((category) => {
      if (filter !== 'all' && category.category_type !== filter) {
        return false;
      }

      if (!query) return true;

      return (
        String(category.name ?? '').toLowerCase().includes(query) ||
        String(category.description ?? '').toLowerCase().includes(query)
      );
    });
  }, [categories, filter, search]);

  const expenseCount = categories.filter(
    (item) => item.category_type === 'expense'
  ).length;

  const incomeCount = categories.filter(
    (item) => item.category_type === 'income'
  ).length;

  const openCreate = () => {
    setEditingCategory(null);
    setModalOpen(true);
  };

  const openEdit = (category) => {
    setEditingCategory(category);
    setModalOpen(true);
  };

  const saveCategory = async (payload) => {
    setSaving(true);
    setError('');
    setNotice('');

    try {
      if (editingCategory) {
        await api.put(`/categories/${editingCategory.id}`, payload);
        setNotice('Category updated successfully.');
      } else {
        await api.post('/categories/', payload);
        setNotice('Category created successfully.');
      }

      setModalOpen(false);
      setEditingCategory(null);
      await loadCategories();
    } finally {
      setSaving(false);
    }
  };

  const toggleCategory = async (category) => {
    setActionLoading(category.id);
    setError('');
    setNotice('');

    try {
      if (category.is_active) {
        await api.patch(`/categories/${category.id}/deactivate`);
        setNotice(`${category.name} deactivated.`);
      } else {
        await api.patch(`/categories/${category.id}/activate`);
        setNotice(`${category.name} activated.`);
      }

      await loadCategories();
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to update category status.');
    } finally {
      setActionLoading(null);
    }
  };

  const removeCategory = async (category) => {
    if (category.is_default) {
      setError('Default categories cannot be deleted.');
      return;
    }

    const confirmed = window.confirm(
      `Delete "${category.name}"? The backend may reject deletion if this category is already in use.`
    );

    if (!confirmed) return;

    setActionLoading(category.id);
    setError('');
    setNotice('');

    try {
      await api.delete(`/categories/${category.id}`);
      setNotice('Category deleted successfully.');
      await loadCategories();
    } catch (err) {
      setError(apiErrorMessage(err) || 'Unable to delete this category.');
    } finally {
      setActionLoading(null);
    }
  };

  return (
    <main className="categories-page">
      <style>{`
        .categories-page {
          --cat-ink: #14243b;
          --cat-muted: #718096;
          --cat-border: #e8edf4;
          width: 100%;
          max-width: 1440px;
          margin: 0 auto;
          padding: 28px;
          color: var(--cat-ink);
        }
        .categories-page * { box-sizing: border-box; }
        .category-header {
          display: flex; justify-content: space-between; align-items: flex-start;
          gap: 20px; margin-bottom: 26px;
        }
        .category-eyebrow {
          display: block; margin-bottom: 8px; color: #2563eb;
          font-size: 10px; font-weight: 800; letter-spacing: 1.5px;
        }
        .category-header h1 {
          margin: 0; font-size: clamp(25px,3vw,34px);
          font-weight: 800; letter-spacing: -1px;
        }
        .category-header p {
          margin: 8px 0 0; color: var(--cat-muted); font-size: 14px;
        }
        .category-button {
          display: inline-flex; align-items: center; justify-content: center;
          gap: 8px; padding: 11px 16px; border: 1px solid transparent;
          border-radius: 10px; font-size: 12px; font-weight: 700;
          cursor: pointer; transition: .2s;
        }
        .category-button:disabled { opacity: .55; cursor: not-allowed; }
        .category-primary {
          color: white; background: linear-gradient(135deg,#2563eb,#0d9488);
          box-shadow: 0 7px 18px #2563eb25;
        }
        .category-primary:hover:not(:disabled) { transform: translateY(-1px); }
        .category-secondary {
          color: #475569; background: white; border-color: var(--cat-border);
        }
        .category-overview {
          display: grid; grid-template-columns: repeat(3,minmax(0,1fr));
          gap: 15px; margin-bottom: 27px;
        }
        .category-stat {
          display: flex; align-items: center; gap: 13px; padding: 18px;
          border: 1px solid var(--cat-border); border-radius: 15px;
          background: white; box-shadow: 0 4px 16px #0f172a06;
        }
        .category-stat-icon {
          display: grid; place-items: center; width: 42px; height: 42px;
          border-radius: 13px; color: #2563eb; background: #eff6ff;
        }
        .category-stat:nth-child(2) .category-stat-icon { color: #ea580c; background: #fff7ed; }
        .category-stat:nth-child(3) .category-stat-icon { color: #059669; background: #ecfdf5; }
        .category-stat span { display: block; color: #94a3b8; font-size: 11px; }
        .category-stat strong { display: block; margin-top: 5px; font-size: 22px; }
        .category-toolbar {
          display: flex; justify-content: space-between; align-items: center;
          gap: 14px; flex-wrap: wrap; margin-bottom: 17px;
        }
        .category-toolbar h2 { margin: 0; font-size: 17px; font-weight: 800; }
        .category-toolbar small { color: #94a3b8; font-size: 11px; }
        .category-toolbar-right { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
        .category-search {
          display: flex; align-items: center; gap: 9px; height: 40px;
          padding: 0 12px; border: 1px solid var(--cat-border);
          border-radius: 10px; background: white; color: #94a3b8;
        }
        .category-search input {
          width: 180px; border: 0; outline: 0; background: transparent;
          color: var(--cat-ink); font-size: 12px;
        }
        .category-filters {
          display: flex; gap: 4px; padding: 4px;
          background: #f1f5f9; border-radius: 10px;
        }
        .category-filter {
          border: 0; border-radius: 7px; padding: 8px 11px;
          background: transparent; color: #64748b; font-size: 11px;
          font-weight: 700; cursor: pointer;
        }
        .category-filter.active {
          background: white; color: #1d4ed8; box-shadow: 0 1px 4px #0f172a12;
        }
        .category-checkbox {
          display: flex; align-items: center; gap: 7px;
          color: #64748b; font-size: 11px; cursor: pointer;
        }
        .category-grid {
          display: grid; grid-template-columns: repeat(3,minmax(0,1fr));
          gap: 13px;
        }
        .category-card {
          min-width: 0; padding: 17px; background: white;
          border: 1px solid var(--cat-border); border-radius: 15px;
          box-shadow: 0 4px 16px #0f172a05; transition: .2s;
        }
        .category-card:hover {
          border-color: #cbdcf7; box-shadow: 0 8px 24px #0f172a09;
          transform: translateY(-1px);
        }
        .category-card-top {
          display: flex; align-items: flex-start; justify-content: space-between;
          gap: 10px;
        }
        .category-card-identity {
          display: flex; align-items: center; gap: 11px; min-width: 0;
        }
        .category-card-icon {
          display: grid; place-items: center; width: 43px; height: 43px;
          flex-shrink: 0; border-radius: 13px;
        }
        .category-card-identity h3 {
          margin: 0; font-size: 14px; font-weight: 800; overflow-wrap: anywhere;
        }
        .category-card-identity p {
          margin: 5px 0 0; color: #94a3b8; font-size: 10px;
        }
        .category-type {
          display: inline-flex; align-items: center; gap: 5px;
          padding: 5px 8px; border-radius: 20px; font-size: 9px;
          font-weight: 800; white-space: nowrap;
        }
        .category-type-expense { background: #fff7ed; color: #c2410c; }
        .category-type-income { background: #ecfdf5; color: #047857; }
        .category-description {
          min-height: 32px; margin: 15px 0; color: #64748b;
          font-size: 11px; line-height: 1.5;
        }
        .category-card-footer {
          display: flex; justify-content: space-between; align-items: center;
          gap: 8px; padding-top: 12px; border-top: 1px solid #f1f5f9;
        }
        .category-default {
          color: #94a3b8; font-size: 10px; font-weight: 600;
        }
        .category-actions { display: flex; gap: 4px; align-items: center; }
        .category-action {
          display: inline-flex; align-items: center; gap: 5px;
          padding: 7px; border: 0; border-radius: 7px;
          background: transparent; color: #2563eb; font-size: 10px;
          font-weight: 700; cursor: pointer;
        }
        .category-action:hover { background: #eff6ff; }
        .category-action.danger { color: #dc2626; }
        .category-action.danger:hover { background: #fef2f2; }
        .category-alert {
          display: flex; align-items: center; gap: 9px; padding: 12px 14px;
          border-radius: 10px; margin-bottom: 16px; font-size: 12px;
        }
        .category-alert-error { color: #b91c1c; background: #fef2f2; border: 1px solid #fecaca; }
        .category-alert-success { color: #047857; background: #ecfdf5; border: 1px solid #a7f3d0; }
        .category-dismiss {
          margin-left: auto; border: 0; background: transparent;
          color: inherit; font-weight: 700; cursor: pointer;
        }
        .category-empty, .category-loading {
          padding: 55px 20px; text-align: center; background: white;
          border: 1px dashed #dbe3ee; border-radius: 15px;
        }
        .category-empty-icon {
          display: grid; place-items: center; width: 54px; height: 54px;
          margin: 0 auto 14px; border-radius: 16px;
          color: #2563eb; background: #eff6ff;
        }
        .category-empty h3 { margin: 0 0 7px; font-size: 16px; }
        .category-empty p { color: #94a3b8; font-size: 12px; margin: 0 0 16px; }
        .category-loading { color: #64748b; font-size: 12px; }
        .category-icon-button {
          display: grid; place-items: center; width: 35px; height: 35px;
          border: 0; border-radius: 9px; color: #64748b;
          background: #f1f5f9; cursor: pointer;
        }
        .category-overlay {
          position: fixed; inset: 0; z-index: 1000; display: flex;
          justify-content: center; align-items: center; padding: 18px;
          background: #0f172a88; backdrop-filter: blur(5px);
        }
        .category-modal {
          width: 100%; max-width: 510px; max-height: 92vh; overflow-y: auto;
          padding: 25px; border-radius: 18px; background: white;
          box-shadow: 0 24px 80px #0f172a35;
        }
        .category-modal-header {
          display: flex; justify-content: space-between; gap: 15px;
          margin-bottom: 21px;
        }
        .category-modal-header h2 { margin: 0; font-size: 22px; }
        .category-modal-header p { margin: 6px 0 0; color: #94a3b8; font-size: 12px; }
        .category-form { display: grid; gap: 15px; }
        .category-field { display: grid; gap: 7px; }
        .category-field > span { color: #475569; font-size: 11px; font-weight: 700; }
        .category-field input, .category-field select, .category-field textarea {
          width: 100%; padding: 11px 12px; border: 1px solid #e2e8f0;
          border-radius: 9px; outline: 0; background: white;
          color: #14243b; font: inherit; font-size: 12px;
        }
        .category-field input:focus, .category-field select:focus, .category-field textarea:focus {
          border-color: #60a5fa; box-shadow: 0 0 0 3px #dbeafe;
        }
        .category-field small { color: #94a3b8; font-size: 10px; }
        .category-field textarea { resize: vertical; }
        .category-colors { display: flex; flex-wrap: wrap; gap: 10px; }
        .category-color {
          width: 26px; height: 26px; border: 3px solid white;
          border-radius: 50%; cursor: pointer; box-shadow: 0 0 0 1px #cbd5e1;
        }
        .category-color.selected { box-shadow: 0 0 0 2px #2563eb; }
        .category-preview {
          display: flex; align-items: center; gap: 11px; padding: 12px;
          background: #f8fafc; border: 1px solid #edf2f7; border-radius: 10px;
        }
        .category-preview-icon {
          display: grid; place-items: center; width: 38px; height: 38px;
          border-radius: 11px;
        }
        .category-preview strong, .category-preview small { display: block; }
        .category-preview strong { font-size: 12px; }
        .category-preview small { margin-top: 4px; color: #94a3b8; font-size: 10px; }
        .category-error {
          display: flex; align-items: center; gap: 8px; padding: 10px;
          border-radius: 8px; color: #b91c1c; background: #fef2f2; font-size: 11px;
        }
        .category-modal-actions { display: flex; justify-content: flex-end; gap: 9px; }
        .category-spin { animation: category-spin 1s linear infinite; }
        @keyframes category-spin { to { transform: rotate(360deg); } }
        @media (max-width: 1050px) {
          .category-grid { grid-template-columns: repeat(2,minmax(0,1fr)); }
        }
        @media (max-width: 700px) {
          .categories-page { padding: 18px 13px; }
          .category-header { flex-direction: column; }
          .category-header > button { width: 100%; }
          .category-overview { gap: 9px; }
          .category-stat { padding: 12px; gap: 8px; }
          .category-stat-icon { width: 34px; height: 34px; }
          .category-stat strong { font-size: 18px; }
          .category-toolbar { align-items: flex-start; flex-direction: column; }
          .category-toolbar-right { width: 100%; }
          .category-search { flex: 1; }
          .category-search input { width: 100%; }
        }
        @media (max-width: 520px) {
          .category-grid { grid-template-columns: 1fr; }
          .category-overview { grid-template-columns: 1fr; }
          .category-stat { padding: 14px; }
          .category-modal { padding: 19px; }
        }
      `}</style>

      <header className="category-header">
        <div>
          <span className="category-eyebrow">FINANCIAL ORGANIZATION</span>
          <h1>Categories</h1>
          <p>Organize transactions into meaningful income and expense groups.</p>
        </div>

        <button
          type="button"
          className="category-button category-primary"
          onClick={openCreate}
        >
          <Plus size={17} />
          Create category
        </button>
      </header>

      {error && (
        <div className="category-alert category-alert-error" role="alert">
          <AlertCircle size={17} />
          {error}
          <button
            type="button"
            className="category-dismiss"
            onClick={() => setError('')}
          >
            Dismiss
          </button>
        </div>
      )}

      {notice && (
        <div className="category-alert category-alert-success" role="status">
          <Check size={17} />
          {notice}
          <button
            type="button"
            className="category-dismiss"
            onClick={() => setNotice('')}
          >
            Dismiss
          </button>
        </div>
      )}

      <section className="category-overview">
        <article className="category-stat">
          <span className="category-stat-icon"><Tag size={20} /></span>
          <div>
            <span>Total categories loaded</span>
            <strong>{categories.length}</strong>
          </div>
        </article>

        <article className="category-stat">
          <span className="category-stat-icon"><ArrowDownLeft size={20} /></span>
          <div>
            <span>Expense categories</span>
            <strong>{expenseCount}</strong>
          </div>
        </article>

        <article className="category-stat">
          <span className="category-stat-icon"><ArrowUpRight size={20} /></span>
          <div>
            <span>Income categories</span>
            <strong>{incomeCount}</strong>
          </div>
        </article>
      </section>

      <section>
        <div className="category-toolbar">
          <div>
            <h2>All categories</h2>
            <small>{filteredCategories.length} categories shown</small>
          </div>

          <div className="category-toolbar-right">
            <label className="category-search">
              <Search size={16} />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search categories..."
                aria-label="Search categories"
              />
            </label>

            <div className="category-filters">
              {FILTERS.map((item) => (
                <button
                  key={item.value}
                  type="button"
                  className={`category-filter ${
                    filter === item.value ? 'active' : ''
                  }`}
                  onClick={() => setFilter(item.value)}
                >
                  {item.label}
                </button>
              ))}
            </div>

            <label className="category-checkbox">
              <input
                type="checkbox"
                checked={showInactive}
                onChange={(event) => setShowInactive(event.target.checked)}
              />
              Include inactive
            </label>

            <button
              type="button"
              className="category-icon-button"
              onClick={loadCategories}
              disabled={loading}
              aria-label="Refresh categories"
              title="Refresh categories"
            >
              {loading ? (
                <LoaderCircle size={17} className="category-spin" />
              ) : (
                <RefreshCw size={17} />
              )}
            </button>
          </div>
        </div>

        {loading ? (
          <div className="category-loading">
            <LoaderCircle size={22} className="category-spin" />
            <p>Loading categories...</p>
          </div>
        ) : filteredCategories.length === 0 ? (
          <div className="category-empty">
            <div className="category-empty-icon">
              <FolderOpen size={25} />
            </div>
            <h3>
              {search || filter !== 'all'
                ? 'No matching categories'
                : 'No categories available'}
            </h3>
            <p>
              {search || filter !== 'all'
                ? 'Try another search term or category filter.'
                : 'Create a category to organize your financial activity.'}
            </p>
            {!search && filter === 'all' && (
              <button
                type="button"
                className="category-button category-primary"
                onClick={openCreate}
              >
                <Plus size={16} />
                Create category
              </button>
            )}
          </div>
        ) : (
          <div className="category-grid">
            {filteredCategories.map((category) => {
              const color = category.color || '#2563eb';
              const isExpense = category.category_type === 'expense';

              return (
                <article className="category-card" key={category.id}>
                  <div className="category-card-top">
                    <div className="category-card-identity">
                      <span
                        className="category-card-icon"
                        style={{
                          color,
                          backgroundColor: `${color}18`,
                        }}
                      >
                        <Tag size={20} />
                      </span>

                      <div>
                        <h3>{category.name}</h3>
                        <p>
                          {category.is_active === false
                            ? 'Inactive'
                            : 'Active'}
                        </p>
                      </div>
                    </div>

                    <span
                      className={`category-type ${
                        isExpense
                          ? 'category-type-expense'
                          : 'category-type-income'
                      }`}
                    >
                      {isExpense ? (
                        <ArrowDownLeft size={12} />
                      ) : (
                        <ArrowUpRight size={12} />
                      )}
                      {isExpense ? 'Expense' : 'Income'}
                    </span>
                  </div>

                  <p className="category-description">
                    {category.description || 'No description provided.'}
                  </p>

                  <div className="category-card-footer">
                    <span className="category-default">
                      {category.is_default ? 'Default category' : 'Custom category'}
                    </span>

                    <div className="category-actions">
                      <button
                        type="button"
                        className="category-action"
                        onClick={() => openEdit(category)}
                        aria-label={`Edit ${category.name}`}
                      >
                        <Edit3 size={13} />
                        Edit
                      </button>

                      <button
                        type="button"
                        className="category-action"
                        onClick={() => toggleCategory(category)}
                        disabled={actionLoading === category.id}
                      >
                        {actionLoading === category.id ? (
                          <LoaderCircle size={13} className="category-spin" />
                        ) : (
                          <RefreshCw size={13} />
                        )}
                        {category.is_active === false ? 'Activate' : 'Disable'}
                      </button>

                      {!category.is_default && (
                        <button
                          type="button"
                          className="category-action danger"
                          onClick={() => removeCategory(category)}
                          disabled={actionLoading === category.id}
                          aria-label={`Delete ${category.name}`}
                        >
                          <Trash2 size={13} />
                        </button>
                      )}
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>

      <CategoryModal
        open={modalOpen}
        category={editingCategory}
        saving={saving}
        onClose={() => {
          if (!saving) setModalOpen(false);
        }}
        onSubmit={saveCategory}
      />
    </main>
  );
}
