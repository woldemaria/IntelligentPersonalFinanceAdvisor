import { useEffect, useState } from 'react';
import { X, Wallet, Save } from 'lucide-react';

const initialValues = {
  title: '',
  description: '',
  amount: '',
  transaction_type: 'expense',
  category_id: '',
  transaction_date: new Date().toISOString().slice(0, 10),
  payment_method: '',
  currency: 'ETB',
};

export default function TransactionForm({
  transaction = null,
  isSaving = false,
  onSubmit,
  onCancel,
}) {
  const [form, setForm] = useState(initialValues);
  const [errors, setErrors] = useState({});

  useEffect(() => {
    if (transaction) {
      setForm({
        title: transaction.title ?? '',
        description: transaction.description ?? '',
        amount: transaction.amount ?? '',
        transaction_type: transaction.transaction_type ?? 'expense',
        category_id: transaction.category_id ?? '',
        transaction_date:
          transaction.transaction_date ??
          new Date().toISOString().slice(0, 10),
        payment_method: transaction.payment_method ?? '',
        currency: transaction.currency ?? 'ETB',
      });
    } else {
      setForm(initialValues);
    }

    setErrors({});
  }, [transaction]);

  const updateField = (event) => {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: name === 'currency' ? value.toUpperCase() : value,
    }));

    setErrors((current) => ({
      ...current,
      [name]: '',
    }));
  };

  const validate = () => {
    const nextErrors = {};
    const amount = Number(form.amount);

    if (form.title.trim().length < 2) {
      nextErrors.title = 'Title must contain at least 2 characters.';
    } else if (form.title.trim().length > 150) {
      nextErrors.title = 'Title cannot exceed 150 characters.';
    }

    if (!form.amount || !Number.isFinite(amount) || amount <= 0) {
      nextErrors.amount = 'Enter an amount greater than zero.';
    } else if (!/^\d+(\.\d{1,2})?$/.test(String(form.amount))) {
      nextErrors.amount = 'Use no more than 2 decimal places.';
    }

    if (!['income', 'expense'].includes(form.transaction_type)) {
      nextErrors.transaction_type = 'Select a valid transaction type.';
    }

    if (
      form.category_id !== '' &&
      (!Number.isInteger(Number(form.category_id)) ||
        Number(form.category_id) <= 0)
    ) {
      nextErrors.category_id = 'Category ID must be a positive integer.';
    }

    if (!form.transaction_date) {
      nextErrors.transaction_date = 'Select a transaction date.';
    }

    if (!/^[A-Z]{3}$/.test(form.currency)) {
      nextErrors.currency = 'Use a three-letter currency code.';
    }

    if (form.description.length > 2000) {
      nextErrors.description = 'Description cannot exceed 2000 characters.';
    }

    if (form.payment_method.length > 50) {
      nextErrors.payment_method = 'Payment method cannot exceed 50 characters.';
    }

    setErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    if (!validate()) return;

    const payload = {
      title: form.title.trim(),
      description: form.description.trim() || null,
      amount: Number(form.amount),
      transaction_type: form.transaction_type,
      category_id: form.category_id
        ? Number(form.category_id)
        : null,
      transaction_date: form.transaction_date,
      payment_method: form.payment_method.trim() || null,
      currency: form.currency,
    };

    await onSubmit(payload);
  };

  return (
    <div className="transaction-form-overlay">
      <section
        className="transaction-form-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="transaction-form-title"
      >
        <div className="transaction-form-header">
          <div>
            <span className="transaction-form-icon">
              <Wallet size={21} />
            </span>
            <div>
              <h2 id="transaction-form-title">
                {transaction ? 'Edit Transaction' : 'New Transaction'}
              </h2>
              <p>Enter your financial transaction details.</p>
            </div>
          </div>

          <button
            type="button"
            className="transaction-close-button"
            onClick={onCancel}
            aria-label="Close form"
          >
            <X size={20} />
          </button>
        </div>

        <form onSubmit={handleSubmit} noValidate>
          <div className="transaction-form-body">
            <div className="transaction-type-selector">
              <button
                type="button"
                className={
                  form.transaction_type === 'expense'
                    ? 'selected expense-option'
                    : ''
                }
                onClick={() =>
                  setForm((current) => ({
                    ...current,
                    transaction_type: 'expense',
                  }))
                }
              >
                Expense
              </button>

              <button
                type="button"
                className={
                  form.transaction_type === 'income'
                    ? 'selected income-option'
                    : ''
                }
                onClick={() =>
                  setForm((current) => ({
                    ...current,
                    transaction_type: 'income',
                  }))
                }
              >
                Income
              </button>
            </div>

            <div className="transaction-form-grid">
              <label className="transaction-field full-width">
                <span>Transaction title *</span>
                <input
                  name="title"
                  value={form.title}
                  onChange={updateField}
                  placeholder="e.g. Grocery shopping"
                  maxLength={150}
                  required
                />
                {errors.title && <small>{errors.title}</small>}
              </label>

              <label className="transaction-field">
                <span>Amount *</span>
                <input
                  name="amount"
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={form.amount}
                  onChange={updateField}
                  placeholder="0.00"
                  required
                />
                {errors.amount && <small>{errors.amount}</small>}
              </label>

              <label className="transaction-field">
                <span>Currency</span>
                <input
                  name="currency"
                  value={form.currency}
                  onChange={updateField}
                  maxLength={3}
                  required
                />
                {errors.currency && <small>{errors.currency}</small>}
              </label>

              <label className="transaction-field">
                <span>Transaction date *</span>
                <input
                  name="transaction_date"
                  type="date"
                  value={form.transaction_date}
                  onChange={updateField}
                  required
                />
                {errors.transaction_date && (
                  <small>{errors.transaction_date}</small>
                )}
              </label>

              <label className="transaction-field">
                <span>Category ID</span>
                <input
                  name="category_id"
                  type="number"
                  min="1"
                  step="1"
                  value={form.category_id}
                  onChange={updateField}
                  placeholder="Optional"
                />
                {errors.category_id && <small>{errors.category_id}</small>}
              </label>

              <label className="transaction-field full-width">
                <span>Payment method</span>
                <input
                  name="payment_method"
                  value={form.payment_method}
                  onChange={updateField}
                  maxLength={50}
                  placeholder="e.g. Cash, Bank transfer, Mobile money"
                />
                {errors.payment_method && (
                  <small>{errors.payment_method}</small>
                )}
              </label>

              <label className="transaction-field full-width">
                <span>Description</span>
                <textarea
                  name="description"
                  value={form.description}
                  onChange={updateField}
                  rows={3}
                  maxLength={2000}
                  placeholder="Additional details (optional)"
                />
                {errors.description && <small>{errors.description}</small>}
              </label>
            </div>
          </div>

          <div className="transaction-form-actions">
            <button
              type="button"
              className="transaction-secondary-button"
              onClick={onCancel}
              disabled={isSaving}
            >
              Cancel
            </button>

            <button
              type="submit"
              className="transaction-primary-button"
              disabled={isSaving}
            >
              <Save size={17} />
              {isSaving
                ? 'Saving...'
                : transaction
                  ? 'Save Changes'
                  : 'Create Transaction'}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
