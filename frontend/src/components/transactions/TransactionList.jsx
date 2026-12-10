import { ListFilter, ReceiptText } from 'lucide-react';
import TransactionTable from './TransactionTable';

export default function TransactionList({
  transactions = [],
  isLoading = false,
  onEdit,
  onDelete,
}) {
  return (
    <section className="transaction-list-card">
      <div className="transaction-list-header">
        <div>
          <span className="transaction-list-icon">
            <ReceiptText size={19} />
          </span>

          <div>
            <h2>Transaction history</h2>
            <p>Review and manage your financial activity.</p>
          </div>
        </div>

        <span className="transaction-record-count">
          <ListFilter size={14} />
          {isLoading
            ? 'Loading'
            : `${transactions.length} ${
                transactions.length === 1 ? 'record' : 'records'
              }`}
        </span>
      </div>

      <TransactionTable
        transactions={transactions}
        isLoading={isLoading}
        onEdit={onEdit}
        onDelete={onDelete}
      />
    </section>
  );
}
