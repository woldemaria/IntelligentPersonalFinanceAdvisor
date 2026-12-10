export function formatCurrency(value, currency = 'ETB', locale = 'en-ET') {
  const amount = Number(value ?? 0);
  if (!Number.isFinite(amount)) return '—';
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(amount);
}

export function formatNumber(value, maximumFractionDigits = 2) {
  const number = Number(value ?? 0);
  if (!Number.isFinite(number)) return '—';
  return new Intl.NumberFormat('en', {
    maximumFractionDigits,
  }).format(number);
}

export function formatPercentage(value) {
  const number = Number(value ?? 0);
  if (!Number.isFinite(number)) return '—';
  return `${number.toFixed(1)}%`;
}
