import { Filter, RotateCcw, Search } from 'lucide-react';

export default function TransactionFilters({
  filters,
  onChange,
  onReset,
}) {
  const update = (event) => {
    onChange({
      [event.target.name]: event.target.value,
    });
  };

  return (
    <section className="transaction-filters">
      <div className="transaction-filters-heading">
        <div>
          <span className="transaction-filter-icon">
            <Filter size={17} />
          </span>
          <div>
            <h3>Filter transactions</h3>
            <p>Find transactions by type or date range.</p>
          </div>
        </div>

        <button
          type="button"
          className="transaction-reset-button"
          onClick={onReset}
        >
          <RotateCcw size={15} />
          Reset filters
        </button>
      </div>

      <div className="transaction-filter-fields">
        <label className="transaction-filter-field">
          <span>Transaction type</span>
          <select
            name="transaction_type"
            value={filters.transaction_type}
            onChange={update}
          >
            <option value="">All transactions</option>
            <option value="income">Income</option>
            <option value="expense">Expenses</option>
          </select>
        </label>

        <label className="transaction-filter-field">
          <span>From date</span>
          <input
            type="date"
            name="start_date"
            value={filters.start_date}
            onChange={update}
          />
        </label>

        <label className="transaction-filter-field">
          <span>To date</span>
          <input
            type="date"
            name="end_date"
            value={filters.end_date}
            min={filters.start_date || undefined}
            onChange={update}
          />
        </label>
      </div>
    </section>
  );
}
