import { useCallback, useEffect, useState } from 'react';
import dashboardService from '../services/dashboardService';

export default function useDashboard(reportingDate = '') {
  const [dashboard, setDashboard] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchDashboard = useCallback(async () => {
    setIsLoading(true);
    setError('');

    try {
      const data = await dashboardService.getDashboard(reportingDate);
      setDashboard(data);
    } catch (err) {
      setError(
        err.message || 'Unable to load your financial dashboard.'
      );
    } finally {
      setIsLoading(false);
    }
  }, [reportingDate]);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  return {
    dashboard,
    isLoading,
    error,
    refreshDashboard: fetchDashboard,
  };
}
