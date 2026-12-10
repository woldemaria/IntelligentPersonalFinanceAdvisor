import api from './api';

const dashboardService = {
  async getDashboard(reportingDate) {
    const params = reportingDate
      ? { reporting_date: reportingDate }
      : {};

    const response = await api.get('/financial-dashboard/', {
      params,
    });

    return response.data;
  },
};

export default dashboardService;
