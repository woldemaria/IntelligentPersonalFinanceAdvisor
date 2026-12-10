import api from './api';

/**
 * Run budget optimization using priority, A*, UCS, or comparison.
 *
 * Backend: POST /optimization/optimize
 */
export async function optimizeBudget(payload) {
  const response = await api.post('/optimization/optimize', payload);
  return response.data;
}

/**
 * Allocate a budget proportionally across categories.
 *
 * Backend: GET /optimization/allocate
 */
export async function allocateBudget(totalBudget, categories) {
  const response = await api.get('/optimization/allocate', {
    params: {
      total_budget: totalBudget,
      categories: categories.join(','),
    },
  });

  return response.data;
}

/**
 * Allocate a budget while respecting minimum and maximum limits.
 *
 * Backend: POST /optimization/allocate/constrained
 */
export async function allocateBudgetWithConstraints(payload) {
  const response = await api.post(
    '/optimization/allocate/constrained',
    payload
  );

  return response.data;
}

const optimizationService = {
  optimizeBudget,
  allocateBudget,
  allocateBudgetWithConstraints,
};

export default optimizationService;
