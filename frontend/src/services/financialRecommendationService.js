import api from './api';

/**
 * Retrieve personalized financial recommendations.
 *
 * Backend:
 * GET /api/v1/financial-recommendations/
 *
 * Supported filters:
 * category: savings, debt, budget, etc.
 * priority: critical, high, medium, low
 */
export async function getFinancialRecommendations(params = {}) {
  const response = await api.get('/financial-recommendations/', {
    params,
  });

  return response.data;
}

const financialRecommendationService = {
  getFinancialRecommendations,
};

export default financialRecommendationService;
