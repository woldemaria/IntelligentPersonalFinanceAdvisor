import api from './api';

/**
 * Retrieve budgets belonging to the authenticated user.
 */
export async function getBudgets(params = {}) {
  const response = await api.get('/budgets/', {
    params,
  });

  return response.data;
}

/**
 * Retrieve the overall budget summary.
 */
export async function getBudgetSummary() {
  const response = await api.get('/budgets/summary');

  return response.data;
}

/**
 * Retrieve progress for an individual budget.
 */
export async function getBudgetProgress(budgetId) {
  const response = await api.get(
    `/budgets/${budgetId}/progress`
  );

  return response.data;
}

/**
 * Retrieve one budget.
 */
export async function getBudget(budgetId) {
  const response = await api.get(
    `/budgets/${budgetId}`
  );

  return response.data;
}

/**
 * Create a new budget.
 */
export async function createBudget(budgetData) {
  const response = await api.post(
    '/budgets/',
    budgetData
  );

  return response.data;
}

/**
 * Update an existing budget.
 */
export async function updateBudget(budgetId, budgetData) {
  const response = await api.put(
    `/budgets/${budgetId}`,
    budgetData
  );

  return response.data;
}

/**
 * Delete a budget.
 */
export async function deleteBudget(budgetId) {
  await api.delete(`/budgets/${budgetId}`);

  return true;
}

const budgetService = {
  getBudgets,
  getBudgetSummary,
  getBudgetProgress,
  getBudget,
  createBudget,
  updateBudget,
  deleteBudget,
};

export default budgetService;
