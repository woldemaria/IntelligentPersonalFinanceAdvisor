import { useState } from 'react';
import {
  Activity,
  AlertCircle,
  ArrowRight,
  BrainCircuit,
  CheckCircle2,
  CircleDollarSign,
  Gauge,
  LoaderCircle,
  Plus,
  RefreshCw,
  Sparkles,
  Trash2,
  TrendingUp,
  Wallet,
} from 'lucide-react';

import { optimizeBudget } from '../services/optimizationService';
import { apiErrorMessage } from '../services/api';

const algorithms = [
  {
    value: 'priority',
    label: 'Priority allocation',
    description: 'Allocate funds according to category priorities.',
  },
  {
    value: 'astar',
    label: 'A* search',
    description: 'Explore allocations using heuristic-guided search.',
  },
  {
    value: 'ucs',
    label: 'Uniform Cost Search',
    description: 'Explore allocations by cumulative cost.',
  },
  {
    value: 'compare',
    label: 'Compare algorithms',
    description: 'Run A* and UCS and select the better valid result.',
  },
];

const currencyFormatter = new Intl.NumberFormat('en-ET', {
  style: 'currency',
  currency: 'ETB',
  minimumFractionDigits: 2,
  maximumFractionDigits: 2,
});

function formatCurrency(value) {
  const amount = Number(value);

  if (!Number.isFinite(amount)) {
    return '—';
  }

  return currencyFormatter.format(amount);
}

function formatNumber(value) {
  return new Intl.NumberFormat().format(Number(value) || 0);
}

const inputStyle = {
  width: '100%',
  minWidth: 0,
  minHeight: 44,
  padding: '10px 12px',
  border: '1px solid #dce4ef',
  borderRadius: 10,
  background: '#fff',
  color: '#172033',
  outline: 'none',
};

const labelStyle = {
  display: 'block',
  marginBottom: 7,
  color: '#475569',
  fontSize: 13,
  fontWeight: 600,
};

const cardStyle = {
  padding: 22,
  border: '1px solid #e5eaf2',
  borderRadius: 18,
  background: '#fff',
  boxShadow: '0 8px 30px rgba(24, 39, 75, 0.05)',
};

function MetricCard({ icon: Icon, label, value, detail, accent }) {
  return (
    <div style={cardStyle}>
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: 12,
        }}
      >
        <span style={{ color: '#718096', fontSize: 13, fontWeight: 600 }}>
          {label}
        </span>

        <span
          style={{
            width: 38,
            height: 38,
            display: 'grid',
            placeItems: 'center',
            borderRadius: 12,
            color: accent,
            background: `${accent}12`,
          }}
        >
          <Icon size={19} />
        </span>
      </div>

      <div
        style={{
          marginTop: 15,
          color: '#172033',
          fontSize: 22,
          fontWeight: 800,
          letterSpacing: '-0.7px',
          overflowWrap: 'anywhere',
        }}
      >
        {value}
      </div>

      <div style={{ marginTop: 5, color: '#8995a8', fontSize: 12 }}>
        {detail}
      </div>
    </div>
  );
}

export default function BudgetOptimization() {
  const [totalBudget, setTotalBudget] = useState('');
  const [algorithm, setAlgorithm] = useState('priority');
  const [stepSize, setStepSize] = useState('10');
  const [maxIterations, setMaxIterations] = useState('10000');

  const [categories, setCategories] = useState([
    {
      id: 1,
      name: '',
      priority: '1',
      minimum: '',
      maximum: '',
    },
  ]);

  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const updateCategory = (id, field, value) => {
    setCategories((current) =>
      current.map((category) =>
        category.id === id
          ? { ...category, [field]: value }
          : category
      )
    );
  };

  const addCategory = () => {
    setCategories((current) => [
      ...current,
      {
        id: Date.now() + Math.random(),
        name: '',
        priority: '1',
        minimum: '',
        maximum: '',
      },
    ]);
  };

  const removeCategory = (id) => {
    setCategories((current) =>
      current.filter((category) => category.id !== id)
    );
  };

  const resetForm = () => {
    setTotalBudget('');
    setAlgorithm('priority');
    setStepSize('10');
    setMaxIterations('10000');
    setCategories([
      {
        id: Date.now(),
        name: '',
        priority: '1',
        minimum: '',
        maximum: '',
      },
    ]);
    setResult(null);
    setError('');
  };

  const handleOptimize = async (event) => {
    event.preventDefault();
    setError('');
    setResult(null);

    const budget = Number(totalBudget);

    if (!Number.isFinite(budget) || budget <= 0) {
      setError('Enter a valid total budget greater than zero.');
      return;
    }

    const validCategories = categories
      .map((category) => ({
        ...category,
        name: category.name.trim(),
      }))
      .filter((category) => category.name);

    if (!validCategories.length) {
      setError('Add at least one budget category.');
      return;
    }

    const categoryNames = validCategories.map(
      (category) => category.name
    );

    const normalizedNames = categoryNames.map((name) =>
      name.toLowerCase()
    );

    if (new Set(normalizedNames).size !== normalizedNames.length) {
      setError('Category names must be unique.');
      return;
    }

    const priorities = {};
    const minimumAllocations = {};
    const maximumAllocations = {};

    for (const category of validCategories) {
      const priority = Number(category.priority);

      if (!Number.isInteger(priority) || priority < 1) {
        setError(
          `Priority for "${category.name}" must be a positive integer.`
        );
        return;
      }

      priorities[category.name] = priority;

      if (category.minimum !== '') {
        const minimum = Number(category.minimum);

        if (!Number.isFinite(minimum) || minimum < 0) {
          setError(
            `Minimum allocation for "${category.name}" must be zero or greater.`
          );
          return;
        }

        minimumAllocations[category.name] = minimum;
      }

      if (category.maximum !== '') {
        const maximum = Number(category.maximum);

        if (!Number.isFinite(maximum) || maximum < 0) {
          setError(
            `Maximum allocation for "${category.name}" must be zero or greater.`
          );
          return;
        }

        maximumAllocations[category.name] = maximum;
      }

      if (
        category.minimum !== '' &&
        category.maximum !== '' &&
        Number(category.minimum) > Number(category.maximum)
      ) {
        setError(
          `The minimum allocation cannot exceed the maximum for "${category.name}".`
        );
        return;
      }
    }

    if (
      algorithm === 'astar' ||
      algorithm === 'ucs' ||
      algorithm === 'compare'
    ) {
      if (!Number.isFinite(Number(stepSize)) || Number(stepSize) <= 0) {
        setError('Search step size must be greater than zero.');
        return;
      }

      if (
        !Number.isInteger(Number(maxIterations)) ||
        Number(maxIterations) < 1 ||
        Number(maxIterations) > 100000
      ) {
        setError('Maximum iterations must be between 1 and 100,000.');
        return;
      }
    }

    const payload = {
      total_budget: budget,
      categories: categoryNames,
      priorities,
      minimum_allocations: minimumAllocations,
      maximum_allocations: maximumAllocations,
      algorithm,
      step_size: Number(stepSize),
      max_iterations: Number(maxIterations),
    };

    setLoading(true);

    try {
      const data = await optimizeBudget(payload);
      setResult(data);

      if (data.status !== 'success') {
        setError(
          data.message ||
            'The optimizer could not find a valid allocation.'
        );
      }
    } catch (err) {
      setError(
        apiErrorMessage(err) ||
          'Unable to optimize the budget. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const allocationEntries = result?.allocation
    ? Object.entries(result.allocation)
    : [];

  const allocatedTotal = Number(result?.allocated_total ?? 0);
  const remainingBudget = Number(result?.remaining_budget ?? 0);
  const budgetValue = Number(result?.total_budget ?? totalBudget ?? 0);

  return (
    <main
      className="page-container"
      style={{
        maxWidth: 1440,
        paddingBottom: 48,
      }}
    >
      <header
        className="page-header"
        style={{
          alignItems: 'center',
          flexWrap: 'wrap',
        }}
      >
        <div>
          <div
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 7,
              marginBottom: 12,
              padding: '6px 10px',
              borderRadius: 30,
              color: '#047857',
              background: '#dff8ed',
              fontSize: 12,
              fontWeight: 700,
            }}
          >
            <Sparkles size={14} />
            AI-POWERED FINANCIAL PLANNING
          </div>

          <h1 className="page-title">Budget Optimization</h1>

          <p>
            Find a balanced allocation for your money using intelligent
            optimization algorithms.
          </p>
        </div>

        <button
          type="button"
          onClick={resetForm}
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 8,
            minHeight: 42,
            padding: '10px 15px',
            border: '1px solid #dce4ef',
            borderRadius: 11,
            color: '#475569',
            background: '#fff',
            fontWeight: 600,
          }}
        >
          <RefreshCw size={16} />
          Reset
        </button>
      </header>

      <section
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(190px, 1fr))',
          gap: 16,
          marginBottom: 24,
        }}
      >
        <MetricCard
          icon={Wallet}
          label="Available budget"
          value={formatCurrency(result?.total_budget ?? totalBudget)}
          detail="Your optimization budget"
          accent="#2563eb"
        />

        <MetricCard
          icon={CircleDollarSign}
          label="Allocated amount"
          value={formatCurrency(result?.allocated_total)}
          detail="Amount assigned by optimizer"
          accent="#059669"
        />

        <MetricCard
          icon={Gauge}
          label="Remaining budget"
          value={formatCurrency(result?.remaining_budget)}
          detail="Unallocated amount"
          accent="#d97706"
        />

        <MetricCard
          icon={Activity}
          label="Search iterations"
          value={formatNumber(result?.iterations)}
          detail="Iterations reported by backend"
          accent="#7c3aed"
        />
      </section>

      <section
        style={{
          display: 'grid',
          gridTemplateColumns: 'minmax(0, 1.05fr) minmax(320px, 0.95fr)',
          gap: 22,
          alignItems: 'start',
        }}
        className="budget-optimization-layout"
      >
        <form onSubmit={handleOptimize} style={cardStyle}>
          <div style={{ marginBottom: 22 }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                marginBottom: 7,
              }}
            >
              <span
                style={{
                  display: 'grid',
                  width: 38,
                  height: 38,
                  placeItems: 'center',
                  borderRadius: 11,
                  color: '#2563eb',
                  background: '#eff6ff',
                }}
              >
                <BrainCircuit size={20} />
              </span>

              <h2 style={{ fontSize: 18, fontWeight: 800 }}>
                Optimization setup
              </h2>
            </div>

            <p style={{ margin: 0, color: '#718096', fontSize: 13 }}>
              Configure your budget and the categories you want to fund.
            </p>
          </div>

          <div style={{ marginBottom: 22 }}>
            <label htmlFor="total-budget" style={labelStyle}>
              Total available budget (ETB)
            </label>

            <div style={{ position: 'relative' }}>
              <CircleDollarSign
                size={18}
                color="#94a3b8"
                style={{
                  position: 'absolute',
                  top: 13,
                  left: 13,
                }}
              />

              <input
                id="total-budget"
                type="number"
                min="0.01"
                step="0.01"
                required
                value={totalBudget}
                onChange={(event) => setTotalBudget(event.target.value)}
                placeholder="Enter your total budget"
                style={{ ...inputStyle, paddingLeft: 41 }}
              />
            </div>
          </div>

          <div style={{ marginBottom: 22 }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: 10,
                marginBottom: 12,
              }}
            >
              <div>
                <h3 style={{ fontSize: 15, fontWeight: 700 }}>
                  Budget categories
                </h3>
                <p
                  style={{
                    margin: '4px 0 0',
                    color: '#8995a8',
                    fontSize: 12,
                  }}
                >
                  Set priorities and optional allocation limits.
                </p>
              </div>

              <button
                type="button"
                onClick={addCategory}
                style={{
                  display: 'inline-flex',
                  alignItems: 'center',
                  gap: 6,
                  padding: '8px 10px',
                  border: '1px solid #bfdbfe',
                  borderRadius: 9,
                  color: '#1d4ed8',
                  background: '#eff6ff',
                  fontSize: 12,
                  fontWeight: 700,
                  whiteSpace: 'nowrap',
                }}
              >
                <Plus size={15} />
                Add category
              </button>
            </div>

            <div style={{ display: 'grid', gap: 12 }}>
              {categories.map((category, index) => (
                <div
                  key={category.id}
                  style={{
                    padding: 14,
                    border: '1px solid #e8edf5',
                    borderRadius: 13,
                    background: '#fbfcfe',
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: 10,
                      marginBottom: 12,
                    }}
                  >
                    <strong style={{ fontSize: 13, color: '#334155' }}>
                      Category {index + 1}
                    </strong>

                    {categories.length > 1 && (
                      <button
                        type="button"
                        onClick={() => removeCategory(category.id)}
                        aria-label={`Remove category ${index + 1}`}
                        style={{
                          display: 'grid',
                          width: 30,
                          height: 30,
                          placeItems: 'center',
                          border: 0,
                          borderRadius: 8,
                          color: '#dc2626',
                          background: '#fef2f2',
                        }}
                      >
                        <Trash2 size={15} />
                      </button>
                    )}
                  </div>

                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'minmax(0, 2fr) minmax(80px, 1fr)',
                      gap: 10,
                    }}
                  >
                    <div>
                      <label
                        htmlFor={`category-name-${category.id}`}
                        style={labelStyle}
                      >
                        Category name
                      </label>

                      <input
                        id={`category-name-${category.id}`}
                        type="text"
                        maxLength={100}
                        value={category.name}
                        onChange={(event) =>
                          updateCategory(
                            category.id,
                            'name',
                            event.target.value
                          )
                        }
                        placeholder="e.g. Housing"
                        style={inputStyle}
                      />
                    </div>

                    <div>
                      <label
                        htmlFor={`category-priority-${category.id}`}
                        style={labelStyle}
                      >
                        Priority
                      </label>

                      <input
                        id={`category-priority-${category.id}`}
                        type="number"
                        min="1"
                        step="1"
                        value={category.priority}
                        onChange={(event) =>
                          updateCategory(
                            category.id,
                            'priority',
                            event.target.value
                          )
                        }
                        style={inputStyle}
                      />
                    </div>
                  </div>

                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: '1fr 1fr',
                      gap: 10,
                      marginTop: 12,
                    }}
                  >
                    <div>
                      <label
                        htmlFor={`category-min-${category.id}`}
                        style={labelStyle}
                      >
                        Minimum (ETB)
                      </label>

                      <input
                        id={`category-min-${category.id}`}
                        type="number"
                        min="0"
                        step="0.01"
                        value={category.minimum}
                        onChange={(event) =>
                          updateCategory(
                            category.id,
                            'minimum',
                            event.target.value
                          )
                        }
                        placeholder="Optional"
                        style={inputStyle}
                      />
                    </div>

                    <div>
                      <label
                        htmlFor={`category-max-${category.id}`}
                        style={labelStyle}
                      >
                        Maximum (ETB)
                      </label>

                      <input
                        id={`category-max-${category.id}`}
                        type="number"
                        min="0"
                        step="0.01"
                        value={category.maximum}
                        onChange={(event) =>
                          updateCategory(
                            category.id,
                            'maximum',
                            event.target.value
                          )
                        }
                        placeholder="Optional"
                        style={inputStyle}
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div style={{ marginBottom: 20 }}>
            <label htmlFor="optimization-algorithm" style={labelStyle}>
              Optimization algorithm
            </label>

            <select
              id="optimization-algorithm"
              value={algorithm}
              onChange={(event) => setAlgorithm(event.target.value)}
              style={inputStyle}
            >
              {algorithms.map((item) => (
                <option key={item.value} value={item.value}>
                  {item.label}
                </option>
              ))}
            </select>

            <p
              style={{
                margin: '7px 0 0',
                color: '#8995a8',
                fontSize: 12,
              }}
            >
              {
                algorithms.find((item) => item.value === algorithm)
                  ?.description
              }
            </p>
          </div>

          {algorithm !== 'priority' && (
            <div
              style={{
                display: 'grid',
                gridTemplateColumns: '1fr 1fr',
                gap: 12,
                marginBottom: 20,
                padding: 14,
                borderRadius: 12,
                background: '#f8faff',
              }}
            >
              <div>
                <label htmlFor="step-size" style={labelStyle}>
                  Search step size (ETB)
                </label>

                <input
                  id="step-size"
                  type="number"
                  min="0.01"
                  step="0.01"
                  value={stepSize}
                  onChange={(event) => setStepSize(event.target.value)}
                  style={inputStyle}
                />
              </div>

              <div>
                <label htmlFor="max-iterations" style={labelStyle}>
                  Maximum iterations
                </label>

                <input
                  id="max-iterations"
                  type="number"
                  min="1"
                  max="100000"
                  step="1"
                  value={maxIterations}
                  onChange={(event) =>
                    setMaxIterations(event.target.value)
                  }
                  style={inputStyle}
                />
              </div>
            </div>
          )}

          {error && (
            <div
              role="alert"
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                gap: 9,
                marginBottom: 17,
                padding: 13,
                border: '1px solid #fecaca',
                borderRadius: 11,
                color: '#b91c1c',
                background: '#fef2f2',
                fontSize: 13,
                lineHeight: 1.5,
              }}
            >
              <AlertCircle size={17} style={{ flexShrink: 0 }} />
              <span>{error}</span>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            style={{
              display: 'flex',
              width: '100%',
              minHeight: 48,
              alignItems: 'center',
              justifyContent: 'center',
              gap: 9,
              border: 0,
              borderRadius: 12,
              color: '#fff',
              background: loading
                ? '#64748b'
                : 'linear-gradient(110deg, #2563eb, #059669)',
              fontWeight: 700,
              boxShadow: '0 8px 18px rgba(37, 99, 235, 0.18)',
            }}
          >
            {loading ? (
              <>
                <LoaderCircle size={18} className="optimization-spin" />
                Optimizing budget...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Optimize my budget
                <ArrowRight size={17} />
              </>
            )}
          </button>
        </form>

        <div style={{ display: 'grid', gap: 20 }}>
          <section style={cardStyle}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                marginBottom: 18,
              }}
            >
              <span
                style={{
                  display: 'grid',
                  width: 38,
                  height: 38,
                  placeItems: 'center',
                  borderRadius: 11,
                  color: '#059669',
                  background: '#ecfdf5',
                }}
              >
                <TrendingUp size={20} />
              </span>

              <div>
                <h2 style={{ fontSize: 17, fontWeight: 800 }}>
                  Allocation results
                </h2>
                <p
                  style={{
                    margin: '3px 0 0',
                    color: '#8995a8',
                    fontSize: 12,
                  }}
                >
                  Results returned by the optimization engine
                </p>
              </div>
            </div>

            {!result ? (
              <div
                style={{
                  display: 'grid',
                  minHeight: 260,
                  placeItems: 'center',
                  padding: 24,
                  border: '1px dashed #dbe4ef',
                  borderRadius: 14,
                  background: '#fafcff',
                  textAlign: 'center',
                }}
              >
                <div>
                  <div
                    style={{
                      display: 'grid',
                      width: 58,
                      height: 58,
                      placeItems: 'center',
                      margin: '0 auto 14px',
                      borderRadius: 18,
                      color: '#2563eb',
                      background: '#eff6ff',
                    }}
                  >
                    <BrainCircuit size={28} />
                  </div>

                  <strong style={{ color: '#334155', fontSize: 14 }}>
                    Ready to optimize
                  </strong>

                  <p
                    style={{
                      maxWidth: 250,
                      margin: '7px auto 0',
                      color: '#8995a8',
                      fontSize: 12,
                    }}
                  >
                    Configure your budget and categories, then run the
                    optimizer to see your allocation.
                  </p>
                </div>
              </div>
            ) : result.status !== 'success' ? (
              <div
                style={{
                  padding: 18,
                  borderRadius: 13,
                  color: '#92400e',
                  background: '#fffbeb',
                }}
              >
                <AlertCircle size={22} />
                <strong
                  style={{
                    display: 'block',
                    marginTop: 10,
                    fontSize: 14,
                  }}
                >
                  No valid allocation found
                </strong>
                <p
                  style={{
                    margin: '6px 0 0',
                    fontSize: 13,
                    lineHeight: 1.6,
                  }}
                >
                  {result.message ||
                    'Try changing your constraints or search settings.'}
                </p>
              </div>
            ) : (
              <>
                <div
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 8,
                    marginBottom: 16,
                    padding: 12,
                    borderRadius: 11,
                    color: '#047857',
                    background: '#ecfdf5',
                    fontSize: 13,
                    fontWeight: 700,
                  }}
                >
                  <CheckCircle2 size={18} />
                  Valid allocation generated
                </div>

                <div style={{ display: 'grid', gap: 16 }}>
                  {allocationEntries.map(([name, amount]) => {
                    const numericAmount = Number(amount);
                    const percentage =
                      budgetValue > 0
                        ? Math.max(
                            0,
                            Math.min(
                              100,
                              (numericAmount / budgetValue) * 100
                            )
                          )
                        : 0;

                    return (
                      <div key={name}>
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            gap: 10,
                            marginBottom: 8,
                          }}
                        >
                          <strong
                            style={{
                              color: '#334155',
                              fontSize: 13,
                              overflowWrap: 'anywhere',
                            }}
                          >
                            {name}
                          </strong>

                          <strong
                            style={{
                              color: '#172033',
                              fontSize: 13,
                              whiteSpace: 'nowrap',
                            }}
                          >
                            {formatCurrency(numericAmount)}
                          </strong>
                        </div>

                        <div
                          style={{
                            height: 9,
                            overflow: 'hidden',
                            borderRadius: 20,
                            background: '#edf1f7',
                          }}
                        >
                          <div
                            style={{
                              width: `${percentage}%`,
                              height: '100%',
                              borderRadius: 20,
                              background:
                                'linear-gradient(90deg, #2563eb, #10b981)',
                              transition: 'width 300ms ease',
                            }}
                          />
                        </div>

                        <div
                          style={{
                            marginTop: 5,
                            color: '#8995a8',
                            fontSize: 11,
                            textAlign: 'right',
                          }}
                        >
                          {percentage.toFixed(1)}% of total budget
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div
                  style={{
                    display: 'grid',
                    gap: 10,
                    marginTop: 22,
                    paddingTop: 17,
                    borderTop: '1px solid #edf1f6',
                  }}
                >
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      gap: 12,
                      fontSize: 13,
                    }}
                  >
                    <span style={{ color: '#718096' }}>
                      Total allocated
                    </span>
                    <strong>{formatCurrency(allocatedTotal)}</strong>
                  </div>

                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      gap: 12,
                      fontSize: 13,
                    }}
                  >
                    <span style={{ color: '#718096' }}>
                      Remaining budget
                    </span>
                    <strong style={{ color: '#059669' }}>
                      {formatCurrency(remainingBudget)}
                    </strong>
                  </div>
                </div>
              </>
            )}
          </section>

          {result?.status === 'success' && (
            <section style={cardStyle}>
              <h3 style={{ marginBottom: 15, fontSize: 15 }}>
                Optimization details
              </h3>

              <div style={{ display: 'grid', gap: 13 }}>
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    gap: 12,
                  }}
                >
                  <span style={{ color: '#718096', fontSize: 13 }}>
                    Selected algorithm
                  </span>
                  <strong style={{ fontSize: 13 }}>
                    {String(result.algorithm || '').toUpperCase()}
                  </strong>
                </div>

                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    gap: 12,
                  }}
                >
                  <span style={{ color: '#718096', fontSize: 13 }}>
                    Optimization cost
                  </span>
                  <strong style={{ fontSize: 13 }}>
                    {result.cost == null
                      ? 'Not available'
                      : String(result.cost)}
                  </strong>
                </div>

                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    gap: 12,
                  }}
                >
                  <span style={{ color: '#718096', fontSize: 13 }}>
                    Iterations
                  </span>
                  <strong style={{ fontSize: 13 }}>
                    {formatNumber(result.iterations)}
                  </strong>
                </div>

                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    gap: 12,
                  }}
                >
                  <span style={{ color: '#718096', fontSize: 13 }}>
                    Optimality
                  </span>
                  <strong
                    style={{
                      color: result.optimal ? '#059669' : '#d97706',
                      fontSize: 13,
                    }}
                  >
                    {result.optimal
                      ? 'Optimal'
                      : 'Not guaranteed'}
                  </strong>
                </div>
              </div>

              {result.message && (
                <p
                  style={{
                    margin: '17px 0 0',
                    padding: 12,
                    borderRadius: 10,
                    color: '#64748b',
                    background: '#f8fafc',
                    fontSize: 12,
                    lineHeight: 1.6,
                  }}
                >
                  {result.message}
                </p>
              )}
            </section>
          )}
        </div>
      </section>

      <style>{`
        @keyframes optimization-spin {
          to { transform: rotate(360deg); }
        }

        .optimization-spin {
          animation: optimization-spin 1s linear infinite;
        }

        @media (max-width: 850px) {
          .budget-optimization-layout {
            grid-template-columns: minmax(0, 1fr) !important;
          }
        }

        @media (max-width: 520px) {
          .page-container {
            padding: 18px 14px !important;
          }
        }
      `}</style>
    </main>
  );
}
