import { useCallback, useEffect, useState } from 'react';
import {
  getTransactions,
  getTransactionSummary,
  createTransaction as createTransactionRequest,
  updateTransaction as updateTransactionRequest,
  deleteTransaction as deleteTransactionRequest,
} from '../services/transactionService';

const initialSummary = {
  total_income: 0,
  total_expenses: 0,
  net_balance: 0,
  currency: 'ETB',
};

export default function useTransactions() {
  const [transactions, setTransactions] = useState([]);
  const [summary, setSummary] = useState(initialSummary);

  const [filters, setFilters] = useState({
    transaction_type: '',
    start_date: '',
    end_date: '',
  });

  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState('');

  const loadTransactions = useCallback(async () => {
    setIsLoading(true);
    setError('');

    try {
      const params = {
        ...(filters.transaction_type && {
          transaction_type: filters.transaction_type,
        }),
        ...(filters.start_date && {
          start_date: filters.start_date,
        }),
        ...(filters.end_date && {
          end_date: filters.end_date,
        }),
      };

      const [transactionData, summaryData] = await Promise.all([
        getTransactions(params),
        getTransactionSummary({
          start_date: filters.start_date || undefined,
          end_date: filters.end_date || undefined,
        }),
      ]);

      setTransactions(
        Array.isArray(transactionData) ? transactionData : []
      );
      setSummary(summaryData || initialSummary);
    } catch (err) {
      setError(
        err.message || 'Unable to load transactions. Please try again.'
      );
    } finally {
      setIsLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    loadTransactions();
  }, [loadTransactions]);

  const createTransaction = async (payload) => {
    setIsSaving(true);
    setError('');

    try {
      const created = await createTransactionRequest(payload);
      await loadTransactions();
      return created;
    } catch (err) {
      setError(err.message || 'Unable to create transaction.');
      throw err;
    } finally {
      setIsSaving(false);
    }
  };

  const updateTransaction = async (id, payload) => {
    setIsSaving(true);
    setError('');

    try {
      const updated = await updateTransactionRequest(id, payload);
      await loadTransactions();
      return updated;
    } catch (err) {
      setError(err.message || 'Unable to update transaction.');
      throw err;
    } finally {
      setIsSaving(false);
    }
  };

  const deleteTransaction = async (id) => {
    setIsSaving(true);
    setError('');

    try {
      await deleteTransactionRequest(id);
      await loadTransactions();
      return true;
    } catch (err) {
      setError(err.message || 'Unable to delete transaction.');
      throw err;
    } finally {
      setIsSaving(false);
    }
  };

  const updateFilters = (nextFilters) => {
    setFilters((current) => ({
      ...current,
      ...nextFilters,
    }));
  };

  return {
    transactions,
    summary,
    filters,
    setFilters: updateFilters,
    isLoading,
    isSaving,
    error,
    refresh: loadTransactions,
    createTransaction,
    updateTransaction,
    deleteTransaction,
  };
}
