import api from './api';

/**
 * Fetch the authenticated user's financial health score.
 *
 * Backend:
 * GET /api/v1/financial-health/score
 */
export async function getFinancialHealthScore() {
  const response = await api.get('/financial-health/score');
  return response.data;
}

const financialHealthService = {
  getFinancialHealthScore,
};

export default financialHealthService;
