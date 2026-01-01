/**
 * Metrics panel with real-time charts and employment stats.
 */

import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { useSimulationStore } from '../stores/simulation';

const ROLE_COLORS = {
  unemployed: '#e74c3c',
  worker: '#3498db',
  entrepreneur: '#2ecc71',
};

export function MetricsPanel() {
  const { state, metricsHistory } = useSimulationStore();

  if (!state) {
    return (
      <div style={styles.container}>
        <p style={styles.loading}>Waiting for connection...</p>
      </div>
    );
  }

  const { metrics, market, government, events } = state;

  // Employment pie chart data
  const employmentData = [
    { name: 'Unemployed', value: metrics.unemployed_count, color: ROLE_COLORS.unemployed },
    { name: 'Workers', value: metrics.worker_count, color: ROLE_COLORS.worker },
    { name: 'Entrepreneurs', value: metrics.entrepreneur_count, color: ROLE_COLORS.entrepreneur },
  ];

  return (
    <div style={styles.container}>
      {/* Employment Distribution */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Employment</h3>
        <div style={styles.employmentRow}>
          <div style={styles.pieContainer}>
            <ResponsiveContainer width="100%" height={100}>
              <PieChart>
                <Pie
                  data={employmentData}
                  dataKey="value"
                  cx="50%"
                  cy="50%"
                  innerRadius={25}
                  outerRadius={40}
                >
                  {employmentData.map((entry, index) => (
                    <Cell key={index} fill={entry.color} />
                  ))}
                </Pie>
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div style={styles.employmentStats}>
            <StatRow label="Unemployed" value={metrics.unemployed_count} color={ROLE_COLORS.unemployed} />
            <StatRow label="Workers" value={metrics.worker_count} color={ROLE_COLORS.worker} />
            <StatRow label="Entrepreneurs" value={metrics.entrepreneur_count} color={ROLE_COLORS.entrepreneur} />
            <div style={styles.unemploymentRate}>
              Unemployment: <strong>{metrics.unemployment_rate}%</strong>
            </div>
          </div>
        </div>
      </div>

      {/* Company Stats */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Companies</h3>
        <div style={styles.companyGrid}>
          <MetricCard label="Active" value={metrics.active_companies} color="#2ecc71" />
          <MetricCard label="Jobs" value={metrics.total_jobs} color="#3498db" />
          <MetricCard label="Avg Salary" value={`$${metrics.average_salary.toFixed(1)}`} color="#f39c12" />
        </div>
      </div>

      {/* Government Stats */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Government</h3>
        <div style={styles.governmentGrid}>
          <div style={styles.treasuryCard}>
            <span style={styles.treasuryLabel}>Treasury</span>
            <span style={styles.treasuryValue}>${government.treasury.toFixed(0)}</span>
          </div>
        </div>
        <div style={styles.governmentStats}>
          <div style={styles.govStatRow}>
            <span style={styles.govStatLabel}>Tax Rate</span>
            <span style={styles.govStatValue}>{(government.transaction_tax_rate * 100).toFixed(0)}%</span>
          </div>
          <div style={styles.govStatRow}>
            <span style={styles.govStatLabel}>Taxes (tick)</span>
            <span style={{ ...styles.govStatValue, color: '#27ae60' }}>+${government.tick_tax_collected.toFixed(1)}</span>
          </div>
          <div style={styles.govStatRow}>
            <span style={styles.govStatLabel}>Subsidies (tick)</span>
            <span style={{ ...styles.govStatValue, color: '#e74c3c' }}>-${government.tick_subsidies_paid.toFixed(1)}</span>
          </div>
          <div style={styles.govStatRow}>
            <span style={styles.govStatLabel}>Total Collected</span>
            <span style={styles.govStatValue}>${government.total_tax_collected.toFixed(0)}</span>
          </div>
          <div style={styles.govStatRow}>
            <span style={styles.govStatLabel}>Total Redistributed</span>
            <span style={styles.govStatValue}>${government.total_redistributed.toFixed(0)}</span>
          </div>
        </div>
      </div>

      {/* Economic Metrics */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Economy</h3>
        <div style={styles.metricsGrid}>
          <MetricCard label="Population" value={metrics.alive_agents} color="#4caf50" />
          <MetricCard label="Deaths" value={metrics.dead_agents} color="#e74c3c" />
          <MetricCard label="Avg Money" value={`$${metrics.average_money.toFixed(0)}`} color="#2196f3" />
          <MetricCard label="Gini" value={metrics.gini_coefficient.toFixed(3)} color="#ff9800" />
          <MetricCard label="Avg Hunger" value={`${metrics.average_hunger.toFixed(0)}%`} color="#e91e63" />
          <MetricCard label="Happiness" value={`${metrics.average_happiness.toFixed(0)}%`} color="#9c27b0" />
        </div>
      </div>

      {/* Market Prices */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Market Prices</h3>
        <div style={styles.priceGrid}>
          <PriceCard label="Food" price={market.prices.food} stock={market.stock.food} color="#27ae60" />
          <PriceCard label="Tools" price={market.prices.tools} stock={market.stock.tools} color="#8e44ad" />
          <PriceCard label="Luxury" price={market.prices.luxury} stock={market.stock.luxury} color="#f39c12" />
        </div>
      </div>

      {/* Gini Chart */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Inequality (Gini)</h3>
        <div style={styles.chartContainer}>
          <ResponsiveContainer width="100%" height={100}>
            <LineChart data={metricsHistory}>
              <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
              <XAxis dataKey="tick" tick={{ fontSize: 9 }} />
              <YAxis domain={[0, 1]} tick={{ fontSize: 9 }} />
              <Tooltip />
              <Line type="monotone" dataKey="gini" stroke="#ff9800" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Events */}
      {events && events.length > 0 && (
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Recent Events</h3>
          <div style={styles.eventsList}>
            {events.map((event, i) => (
              <div key={i} style={styles.eventItem}>{event}</div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function MetricCard({ label, value, color }: { label: string; value: string | number; color: string }) {
  return (
    <div style={styles.metricCard}>
      <span style={styles.metricLabel}>{label}</span>
      <span style={{ ...styles.metricValue, color }}>{value}</span>
    </div>
  );
}

function StatRow({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div style={styles.statRow}>
      <span style={{ ...styles.statDot, backgroundColor: color }} />
      <span style={styles.statLabel}>{label}</span>
      <span style={styles.statValue}>{value}</span>
    </div>
  );
}

function PriceCard({ label, price, stock, color }: { label: string; price: number; stock: number; color: string }) {
  return (
    <div style={{ ...styles.priceCard, borderTop: `3px solid ${color}` }}>
      <span style={styles.priceLabel}>{label}</span>
      <span style={styles.priceValue}>${price.toFixed(2)}</span>
      <span style={styles.priceStock}>Stock: {stock}</span>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    padding: '12px',
    backgroundColor: '#fff',
    borderRadius: '8px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
    display: 'flex',
    flexDirection: 'column',
    gap: '12px',
    overflowY: 'auto',
    maxHeight: 'calc(100vh - 150px)',
  },
  loading: {
    color: '#999',
    textAlign: 'center',
  },
  section: {
    borderBottom: '1px solid #f0f0f0',
    paddingBottom: '12px',
  },
  sectionTitle: {
    fontSize: '11px',
    color: '#666',
    textTransform: 'uppercase',
    marginBottom: '8px',
    fontWeight: 600,
    letterSpacing: '0.5px',
  },
  employmentRow: {
    display: 'flex',
    gap: '8px',
  },
  pieContainer: {
    width: '100px',
    height: '100px',
  },
  employmentStats: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'center',
    gap: '4px',
  },
  statRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '6px',
    fontSize: '12px',
  },
  statDot: {
    width: '8px',
    height: '8px',
    borderRadius: '50%',
  },
  statLabel: {
    color: '#666',
    flex: 1,
  },
  statValue: {
    fontWeight: 'bold',
    color: '#333',
  },
  unemploymentRate: {
    marginTop: '4px',
    fontSize: '11px',
    color: '#666',
    paddingTop: '4px',
    borderTop: '1px solid #eee',
  },
  companyGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(3, 1fr)',
    gap: '6px',
  },
  metricsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(3, 1fr)',
    gap: '6px',
  },
  metricCard: {
    display: 'flex',
    flexDirection: 'column',
    padding: '6px',
    backgroundColor: '#f8f9fa',
    borderRadius: '4px',
    textAlign: 'center',
  },
  metricLabel: {
    fontSize: '9px',
    color: '#666',
    textTransform: 'uppercase',
  },
  metricValue: {
    fontSize: '14px',
    fontWeight: 'bold',
  },
  priceGrid: {
    display: 'flex',
    gap: '6px',
  },
  priceCard: {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    padding: '6px',
    backgroundColor: '#f8f9fa',
    borderRadius: '4px',
    textAlign: 'center',
  },
  priceLabel: {
    fontSize: '10px',
    color: '#666',
  },
  priceValue: {
    fontSize: '14px',
    fontWeight: 'bold',
    color: '#333',
  },
  priceStock: {
    fontSize: '9px',
    color: '#999',
  },
  chartContainer: {
    height: '100px',
  },
  eventsList: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  eventItem: {
    fontSize: '11px',
    color: '#666',
    padding: '4px 8px',
    backgroundColor: '#f8f9fa',
    borderRadius: '4px',
    borderLeft: '3px solid #3498db',
  },
  governmentGrid: {
    marginBottom: '8px',
  },
  treasuryCard: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: '10px 12px',
    backgroundColor: '#1a5f2a',
    borderRadius: '6px',
    color: '#fff',
  },
  treasuryLabel: {
    fontSize: '12px',
    fontWeight: 500,
  },
  treasuryValue: {
    fontSize: '18px',
    fontWeight: 'bold',
  },
  governmentStats: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  govStatRow: {
    display: 'flex',
    justifyContent: 'space-between',
    fontSize: '11px',
    padding: '2px 0',
  },
  govStatLabel: {
    color: '#666',
  },
  govStatValue: {
    fontWeight: 600,
    color: '#333',
  },
};
