import {
  ArrowDownLeft,
  ArrowUpRight,
  CalendarDays,
  CreditCard,
  Edit3,
  ReceiptText,
  Trash2,
} from 'lucide-react';

function formatAmount(amount, currency = 'ETB') {
  const value = Number(amount);

  if (!Number.isFinite(value)) return '—';

  try {
    return new Intl.NumberFormat('en-ET', {
      style: 'currency',
      currency,
      maximumFractionDigits: 2,
    }).format(value);
  } catch {
    return `${currency} ${value.toLocaleString('en-ET', {
      maximumFractionDigits: 2,
    })}`;
  }
}

function formatDate(value) {
  if (!value) return '—';

  const date = new Date(`${value}T00:00:00`);

  if (Number.isNaN(date.getTime())) return value;

  return new Intl.DateTimeFormat('en-ET', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  }).format(date);
}

export default function TransactionTable({
  transactions = [],
  isLoading = false,
  onEdit,
  onDelete,
}) {
  if (isLoading) {
    return (
      <div className="transaction-table-state">
        <div className="transaction-loading-spinner" />
        <p>Loading your transactions...</p>
      </div>
    );
  }

  if (transactions.length === 0) {
    return (
      <div className="transaction-table-state">
        <span className="transaction-empty-icon">
          <ReceiptText size={30} />
        </span>
        <h3>No transactions found</h3>
        <p>
          Your transactions will appear here after you record your income
          or expenses.
        </p>
      </div>
    );
  }

  return (
    <div className="transaction-table-wrapper">
      <table className="transaction-table">
        <thead>
          <tr>
            <th>Transaction</th>
            <th>Category</th>
            <th>Date</th>
            <th>Payment method</th>
            <th>Amount</th>
            <th>Actions</th>
          </tr>
        </thead>

        <tbody>
          {transactions.map((transaction) => {
            const isIncome =
              transaction.transaction_type === 'income';

            return (
              <tr key={transaction.id}>
                <td>
                  <div className="transaction-title-cell">
                    <span
                      className={`transaction-type-icon ${
                        isIncome ? 'income' : 'expense'
                      }`}
                    >
                      {isIncome ? (
                        <ArrowDownLeft size={18} />
                      ) : (
                        <ArrowUpRight size={18} />
                      )}
                    </span>

                    <div>
                      <strong>{transaction.title}</strong>
                      {transaction.description && (
                        <span className="transaction-description">
                          {transaction.description}
                        </span>
                      )}
                    </div>
                  </div>
                </td>

                <td>
                  {transaction.category_id
                    ? `Category #${transaction.category_id}`
                    : 'Uncategorized'}
                </td>

                <td>
                  <span className="transaction-date-cell">
                    <CalendarDays size={14} />
                    {formatDate(transaction.transaction_date)}
                  </span>
                </td>

                <td>
                  <span className="transaction-payment-cell">
                    {transaction.payment_method ? (
                      <>
                        <CreditCard size={14} />
                        {transaction.payment_method}
                      </>
                    ) : (
                      '—'
                    )}
                  </span>
                </td>

                <td>
                  <strong
                    className={`transaction-amount ${
                      isIncome ? 'income' : 'expense'
                    }`}
                  >
                    {isIncome ? '+' : '−'}
                    {formatAmount(
                      transaction.amount,
                      transaction.currency
                    )}
                  </strong>
                </td>

                <td>
                  <div className="transaction-row-actions">
                    <button
                      type="button"
                      className="transaction-edit-action"
                      onClick={() => onEdit?.(transaction)}
                      aria-label={`Edit ${transaction.title}`}
                      title="Edit transaction"
                    >
                      <Edit3 size={16} />
                    </button>

                    <button
                      type="button"
                      className="transaction-delete-action"
                      onClick={() => onDelete?.(transaction)}
                      aria-label={`Delete ${transaction.title}`}
                      title="Delete transaction"
                    >
                      <Trash2 size={16} />
                    </button>
                  </div>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
