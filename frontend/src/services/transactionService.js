import api from './api';

/**
 * Retrieve transactions with optional filters and pagination.
 * Backend: GET /transactions/
 */
export async function getTransactions({
  transaction_type,
  start_date,
  end_date,
  skip = 0,
  limit = 100,
} = {}) {
  const params = { skip, limit };

  if (transaction_type) params.transaction_type = transaction_type;
  if (start_date) params.start_date = start_date;
  if (end_date) params.end_date = end_date;

  const response = await api.get('/transactions/', { params });
  return response.data;
}

/**
 * Retrieve income, expenses, and net balance.
 * Backend: GET /transactions/summary
 */
export async function getTransactionSummary({
  start_date,
  end_date,
} = {}) {
  const params = {};

  if (start_date) params.start_date = start_date;
  if (end_date) params.end_date = end_date;

  const response = await api.get('/transactions/summary', { params });
  return response.data;
}

/**
 * Retrieve one transaction.
 * Backend: GET /transactions/{id}
 */
export async function getTransaction(id) {
  const response = await api.get(`/transactions/${id}`);
  return response.data;
}

/**
 * Create an income or expense transaction.
 * Backend: POST /transactions/
 */
export async function createTransaction(payload) {
  const response = await api.post('/transactions/', payload);
  return response.data;
}

/**
 * Update an existing transaction.
 * Backend: PUT /transactions/{id}
 */
export async function updateTransaction(id, payload) {
  const response = await api.put(`/transactions/${id}`, payload);
  return response.data;
}

/**
 * Delete a transaction.
 * Backend: DELETE /transactions/{id}
 */
export async function deleteTransaction(id) {
  await api.delete(`/transactions/${id}`);
  return true;
}

const transactionService = {
  getTransactions,
  getTransactionSummary,
  getTransaction,
  createTransaction,
  updateTransaction,
  deleteTransaction,
};

export default transactionService;
