import api from './api';

/**
 * Retrieve categories.
 *
 * @param {Object} params
 * @param {string} params.category_type - income or expense
 * @param {boolean} params.active_only
 * @param {boolean} params.include_defaults
 * @param {number} params.skip
 * @param {number} params.limit
 */
export async function getCategories(params = {}) {
  const response = await api.get('/categories/', {
    params,
  });

  return response.data;
}

/**
 * Retrieve one category by ID.
 */
export async function getCategory(categoryId) {
  const response = await api.get(`/categories/${categoryId}`);

  return response.data;
}

/**
 * Create a category.
 */
export async function createCategory(categoryData) {
  const response = await api.post('/categories/', categoryData);

  return response.data;
}

/**
 * Update an existing category.
 */
export async function updateCategory(categoryId, categoryData) {
  const response = await api.put(
    `/categories/${categoryId}`,
    categoryData
  );

  return response.data;
}

/**
 * Activate a category.
 */
export async function activateCategory(categoryId) {
  const response = await api.patch(
    `/categories/${categoryId}/activate`
  );

  return response.data;
}

/**
 * Deactivate a category.
 */
export async function deactivateCategory(categoryId) {
  const response = await api.patch(
    `/categories/${categoryId}/deactivate`
  );

  return response.data;
}

/**
 * Delete a category.
 */
export async function deleteCategory(categoryId) {
  await api.delete(`/categories/${categoryId}`);

  return true;
}

const categoryService = {
  getCategories,
  getCategory,
  createCategory,
  updateCategory,
  activateCategory,
  deactivateCategory,
  deleteCategory,
};

export default categoryService;
