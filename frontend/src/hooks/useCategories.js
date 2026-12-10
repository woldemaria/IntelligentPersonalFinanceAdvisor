import { useCallback, useEffect, useRef, useState } from 'react';

import {
  getCategories,
  getCategory,
  createCategory,
  updateCategory,
  activateCategory,
  deactivateCategory,
  deleteCategory,
} from '../services/categoryService';

import { apiErrorMessage } from '../services/api';

const EMPTY_PARAMS = {};

function extractCategories(response) {
  if (Array.isArray(response)) {
    return response;
  }

  if (Array.isArray(response?.items)) {
    return response.items;
  }

  if (Array.isArray(response?.categories)) {
    return response.categories;
  }

  return [];
}

export default function useCategories(initialParams = EMPTY_PARAMS) {
  const paramsRef = useRef(initialParams);

  // Keep the latest parameters without causing refresh effects to loop.
  paramsRef.current = initialParams;

  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState(null);

  const refresh = useCallback(async (overrides = {}) => {
    setLoading(true);
    setError(null);

    try {
      const response = await getCategories({
        ...paramsRef.current,
        ...overrides,
      });

      const items = extractCategories(response);
      setCategories(items);

      return items;
    } catch (err) {
      const message = apiErrorMessage(err);
      setError(message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh().catch(() => {
      // The error is already stored in hook state.
    });
  }, [refresh]);

  const runMutation = useCallback(
    async (operation) => {
      setSaving(true);
      setError(null);

      try {
        const result = await operation();
        await refresh();
        return result;
      } catch (err) {
        setError(apiErrorMessage(err));
        throw err;
      } finally {
        setSaving(false);
      }
    },
    [refresh]
  );

  const addCategory = useCallback(
    (categoryData) =>
      runMutation(() => createCategory(categoryData)),
    [runMutation]
  );

  const editCategory = useCallback(
    (categoryId, categoryData) =>
      runMutation(() => updateCategory(categoryId, categoryData)),
    [runMutation]
  );

  const removeCategory = useCallback(
    (categoryId) =>
      runMutation(() => deleteCategory(categoryId)),
    [runMutation]
  );

  const enableCategory = useCallback(
    (categoryId) =>
      runMutation(() => activateCategory(categoryId)),
    [runMutation]
  );

  const disableCategory = useCallback(
    (categoryId) =>
      runMutation(() => deactivateCategory(categoryId)),
    [runMutation]
  );

  const fetchCategory = useCallback(async (categoryId) => {
    setError(null);

    try {
      return await getCategory(categoryId);
    } catch (err) {
      setError(apiErrorMessage(err));
      throw err;
    }
  }, []);

  const clearError = useCallback(() => {
    setError(null);
  }, []);

  return {
    categories,
    loading,
    saving,
    error,

    refresh,
    addCategory,
    editCategory,
    removeCategory,
    enableCategory,
    disableCategory,
    fetchCategory,
    clearError,

    setCategories,
  };
}
