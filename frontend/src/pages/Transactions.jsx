import { useMemo, useState } from 'react';
import {
  ArrowDownLeft,
  ArrowUpRight,
  Plus,
  RefreshCw,
  Search,
  Wallet,
  TrendingUp,
  AlertCircle,
  X,
} from 'lucide-react';

import useTransactions from '../hooks/useTransactions';
import TransactionForm from '../components/transactions/TransactionForm';
import TransactionFilters from '../components/transactions/TransactionFilters';
import TransactionList from '../components/transactions/TransactionList';

import './Transactions.css';

function formatCurrency(value, currency = 'ETB') {
  const amount = Number(value ?? 0);

  if (!Number.isFinite(amount)) return '—';

  try {
    return new Intl.NumberFormat('en-ET', {
      style: 'currency',
      currency,
      maximumFractionDigits: 2,
    }).format(amount);
  } catch {
    return `${currency} ${amount.toLocaleString('en-ET', {
      maximumFractionDigits: 2,
    })}`;
  }
}

function SummaryCard({ title, value, description, icon, variant }) {
  return (
    <article className={`transactions-summary-card ${variant}`}>
      <div className="transactions-summary-top">
        <span className="transactions-summary-icon">{icon}</span>
        <span className="transactions-summary-label">{title}</span>
      </div>

      <strong className="transactions-summary-value">{value}</strong>
      <span className="transactions-summary-description">
        {description}
      </span>
    </article>
  );
}

export default function Transactions() {
  const {
    transactions,
    summary,
    filters,
    setFilters,
    isLoading,
    isSaving,
    error,
    refresh,
    createTransaction,
    updateTransaction,
    deleteTransaction,
  } = useTransactions();

  const [showForm, setShowForm] = useState(false);
  const [editingTransaction, setEditingTransaction] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [pageError, setPageError] = useState('');

  const currency = summary?.currency || 'ETB';

  const visibleTransactions = useMemo(() => {
    const query = searchTerm.trim().toLowerCase();

    if (!query) return transactions;

    return transactions.filter((transaction) => {
      const searchable = [
        transaction.title,
        transaction.description,
        transaction.payment_method,
        transaction.transaction_type,
        transaction.category_id,
      ]
        .filter(Boolean)
        .join(' ')
        .toLowerCase();

      return searchable.includes(query);
    });
  }, [transactions, searchTerm]);

  const openCreateForm = () => {
    setEditingTransaction(null);
    setPageError('');
    setShowForm(true);
  };

  const openEditForm = (transaction) => {
    setEditingTransaction(transaction);
    setPageError('');
    setShowForm(true);
  };

  const closeForm = () => {
    if (isSaving) return;

    setShowForm(false);
    setEditingTransaction(null);
  };

  const handleFormSubmit = async (payload) => {
    setPageError('');

    try {
      if (editingTransaction) {
        await updateTransaction(editingTransaction.id, payload);
      } else {
        await createTransaction(payload);
      }

      setShowForm(false);
      setEditingTransaction(null);
    } catch (err) {
      setPageError(
        err.message || 'Unable to save the transaction. Please try again.'
      );
    }
  };

  const handleDelete = async (transaction) => {
    const confirmed = window.confirm(
      `Delete "${transaction.title}"? This action cannot be undone.`
    );

    if (!confirmed) return;

    setPageError('');

    try {
      await deleteTransaction(transaction.id);
    } catch (err) {
      setPageError(
        err.message || 'Unable to delete the transaction.'
      );
    }
  };

  const handleResetFilters = () => {
    setFilters({
      transaction_type: '',
      start_date: '',
      end_date: '',
    });
    setSearchTerm('');
  };

  return (
    <main className="page-container transactions-page">
      <header className="transactions-page-header">
        <div>
          <span className="transactions-eyebrow">
            FINANCIAL ACTIVITY
          </span>

          <h1 className="page-title">Transactions</h1>

          <p className="transactions-page-subtitle">
            Track your income and expenses, understand your cash flow,
            and keep your financial records organized.
          </p>
        </div>

        <div className="transactions-header-actions">
          <button
            type="button"
            className="transactions-refresh-button"
            onClick={refresh}
            disabled={isLoading}
            title="Refresh transactions"
          >
            <RefreshCw
              size={17}
              className={isLoading ? 'transactions-spinning' : ''}
            />
            Refresh
          </button>

          <button
            type="button"
            className="transactions-add-button"
            onClick={openCreateForm}
          >
            <Plus size={19} />
            Add transaction
          </button>
        </div>
      </header>

      {(error || pageError) && (
        <div className="transactions-error-banner" role="alert">
          <AlertCircle size={18} />
          <span>{pageError || error}</span>

          <button
            type="button"
            onClick={() => setPageError('')}
            aria-label="Dismiss error"
          >
            <X size={17} />
          </button>
        </div>
      )}

      <section className="transactions-summary-grid">
        <SummaryCard
          title="Total income"
          value={formatCurrency(summary.total_income, currency)}
          description="Money received"
          icon={<ArrowDownLeft size={21} />}
          variant="income-card"
        />

        <SummaryCard
          title="Total expenses"
          value={formatCurrency(summary.total_expenses, currency)}
          description="Money spent"
          icon={<ArrowUpRight size={21} />}
          variant="expense-card"
        />

        <SummaryCard
          title="Net balance"
          value={formatCurrency(summary.net_balance, currency)}
          description="Income minus expenses"
          icon={<Wallet size={21} />}
          variant="balance-card"
        />

        <SummaryCard
          title="Transactions"
          value={transactions.length.toLocaleString('en-ET')}
          description="Currently loaded records"
          icon={<TrendingUp size={21} />}
          variant="count-card"
        />
      </section>

      <TransactionFilters
        filters={filters}
        onChange={setFilters}
        onReset={handleResetFilters}
      />

      <section className="transactions-search-row">
        <div className="transactions-search-box">
          <Search size={18} />

          <input
            type="search"
            value={searchTerm}
            onChange={(event) => setSearchTerm(event.target.value)}
            placeholder="Search loaded transactions..."
            aria-label="Search transactions"
          />

          {searchTerm && (
            <button
              type="button"
              onClick={() => setSearchTerm('')}
              aria-label="Clear search"
            >
              <X size={16} />
            </button>
          )}
        </div>

        <span className="transactions-results-count">
          {visibleTransactions.length} of {transactions.length} records
        </span>
      </section>

      <TransactionList
        transactions={visibleTransactions}
        isLoading={isLoading}
        onEdit={openEditForm}
        onDelete={handleDelete}
      />

      {showForm && (
        <TransactionForm
          transaction={editingTransaction}
          isSaving={isSaving}
          onSubmit={handleFormSubmit}
          onCancel={closeForm}
        />
      )}
    </main>
  );
}
