import api from './api';

export async function getFinancialSummary(params = {}) {
  const response = await api.get('/reports/summary', { params });
  return response.data;
}

export async function getBudgetReport() {
  const response = await api.get('/reports/budgets');
  return response.data;
}

export async function getSavingsReport() {
  const response = await api.get('/reports/savings');
  return response.data;
}

export async function getDebtReport() {
  const response = await api.get('/reports/debts');
  return response.data;
}

export async function getRecurringReport(currency = 'ETB') {
  const response = await api.get('/recurring-reports/summary', {
    params: { currency },
  });
  return response.data;
}

export async function getRecurringReportByType(
  transactionType,
  currency = 'ETB',
) {
  const response = await api.get('/recurring-reports/by-type', {
    params: { transaction_type: transactionType, currency },
  });
  return response.data;
}

const reportService = {
  getFinancialSummary,
  getBudgetReport,
  getSavingsReport,
  getDebtReport,
  getRecurringReport,
  getRecurringReportByType,
};

export default reportService;
