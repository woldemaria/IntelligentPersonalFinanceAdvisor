import { useCallback, useEffect, useState } from 'react';

import {
  getBudgets,
  getBudgetSummary,
  getBudget,
  getBudgetProgress,
  createBudget,
  updateBudget,
  deleteBudget,
} from '../services/budgetService';

import { apiErrorMessage } from '../services/api';

export default function useBudgets(initialParams = {}) {
  const [budgets, setBudgets] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  /**
   * Load budgets and the overall summary.
   */
  const refresh = useCallback(async (params = initialParams) => {
    setLoading(true);
    setError(null);

    try {
      const [budgetResponse, summaryResponse] = await Promise.all([
        getBudgets(params),
        getBudgetSummary(),
      ]);

      const items = Array.isArray(budgetResponse)
        ? budgetResponse
        : budgetResponse?.items ??
          budgetResponse?.budgets ??
          [];

      setBudgets(Array.isArray(items) ? items : []);
      setSummary(summaryResponse ?? null);

      return {
        budgets: Array.isArray(items) ? items : [],
        summary: summaryResponse ?? null,
      };
    } catch (err) {
      const message =
        apiErrorMessage(err) || 'Unable to load budgets.';

      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, [initialParams]);

  /**
   * Load budgets on initial mount.
   */
  useEffect(() => {
    refresh().catch(() => {});
  }, [refresh]);

  /**
   * Create a budget and refresh the list.
   */
  const addBudget = useCallback(async (budgetData) => {
    setSaving(true);
    setError(null);

    try {
      const created = await createBudget(budgetData);
      await refresh();

      return created;
    } catch (err) {
      setError(
        apiErrorMessage(err) || 'Unable to create budget.'
      );
      throw err;
    } finally {
      setSaving(false);
    }
  }, [refresh]);

  /**
   * Update a budget and refresh the list.
   */
  const editBudget = useCallback(async (budgetId, budgetData) => {
    setSaving(true);
    setError(null);

    try {
      const updated = await updateBudget(budgetId, budgetData);
      await refresh();

      return updated;
    } catch (err) {
      setError(
        apiErrorMessage(err) || 'Unable to update budget.'
      );
      throw err;
    } finally {
      setSaving(false);
    }
  }, [refresh]);

  /**
   * Remove a budget and refresh the list.
   */
  const removeBudget = useCallback(async (budgetId) => {
    setSaving(true);
    setError(null);

    try {
      await deleteBudget(budgetId);
      await refresh();

      return true;
    } catch (err) {
      setError(
        apiErrorMessage(err) || 'Unable to delete budget.'
      );
      throw err;
    } finally {
      setSaving(false);
    }
  }, [refresh]);

  /**
   * Retrieve an individual budget.
   */
  const fetchBudget = useCallback(async (budgetId) => {
    setError(null);

    try {
      return await getBudget(budgetId);
    } catch (err) {
      setError(
        apiErrorMessage(err) || 'Unable to retrieve budget.'
      );
      throw err;
    }
  }, []);

  /**
   * Retrieve progress for an individual budget.
   */
  const fetchBudgetProgress = useCallback(async (budgetId) => {
    setError(null);

    try {
      return await getBudgetProgress(budgetId);
    } catch (err) {
      setError(
        apiErrorMessage(err) || 'Unable to retrieve budget progress.'
      );
      throw err;
    }
  }, []);

  /**
   * Clear the current error.
   */
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    budgets,
    summary,
    loading,
    saving,
    error,

    refresh,
    addBudget,
    editBudget,
    removeBudget,
    fetchBudget,
    fetchBudgetProgress,
    clearError,

    setBudgets,
    setSummary,
  };
}
