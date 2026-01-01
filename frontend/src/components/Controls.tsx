/**
 * Control panel for the simulation.
 */

import { useState } from 'react';
import { useSimulationStore } from '../stores/simulation';

interface Props {
  onStart: () => void;
  onPause: () => void;
  onSpeedChange: (speed: number) => void;
  onAddAgent: () => void;
  onAddAgents: (count: number) => void;
  onAddFood: (amount: number) => void;
  onSetTaxRate: (rate: number) => void;
}

export function Controls({
  onStart,
  onPause,
  onSpeedChange,
  onAddAgent,
  onAddAgents,
  onAddFood,
  onSetTaxRate,
}: Props) {
  const { state, connected, speed } = useSimulationStore();
  const [localSpeed, setLocalSpeed] = useState(speed);
  const [taxRate, setTaxRate] = useState(10); // 10%

  const isRunning = state?.running ?? false;
  const currentTaxRate = state?.government?.transaction_tax_rate ?? 0.1;

  const handleSpeedChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newSpeed = parseInt(e.target.value, 10);
    setLocalSpeed(newSpeed);
    onSpeedChange(newSpeed);
  };

  const handleTaxRateChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newRate = parseInt(e.target.value, 10);
    setTaxRate(newRate);
    onSetTaxRate(newRate / 100);
  };

  return (
    <div style={styles.container}>
      {/* Connection Status */}
      <div style={styles.row}>
        <div
          style={{
            ...styles.indicator,
            backgroundColor: connected ? '#4caf50' : '#f44336',
          }}
        />
        <span style={styles.status}>
          {connected ? 'Connected' : 'Disconnected'}
        </span>
      </div>

      {/* Play/Pause */}
      <div style={styles.row}>
        <button
          onClick={isRunning ? onPause : onStart}
          style={{
            ...styles.button,
            backgroundColor: isRunning ? '#ff9800' : '#4caf50',
          }}
        >
          {isRunning ? 'Pause' : 'Start'}
        </button>
      </div>

      {/* Speed Control */}
      <div style={styles.row}>
        <label style={styles.label}>
          Speed: {localSpeed} ticks/s
          <input
            type="range"
            min="1"
            max="30"
            value={localSpeed}
            onChange={handleSpeedChange}
            style={styles.slider}
          />
        </label>
      </div>

      <div style={styles.divider} />

      {/* Add Agents */}
      <div style={styles.row}>
        <span style={styles.sectionTitle}>Add Agents</span>
      </div>
      <div style={styles.buttonRow}>
        <button onClick={onAddAgent} style={styles.buttonSmall}>+1</button>
        <button onClick={() => onAddAgents(10)} style={styles.buttonSmall}>+10</button>
        <button onClick={() => onAddAgents(50)} style={styles.buttonSmall}>+50</button>
      </div>

      <div style={styles.divider} />

      {/* Add Food */}
      <div style={styles.row}>
        <span style={styles.sectionTitle}>Add Food</span>
      </div>
      <div style={styles.buttonRow}>
        <button onClick={() => onAddFood(10)} style={styles.buttonSmall}>+10</button>
        <button onClick={() => onAddFood(50)} style={styles.buttonSmall}>+50</button>
        <button onClick={() => onAddFood(100)} style={styles.buttonSmall}>+100</button>
      </div>

      <div style={styles.divider} />

      {/* Government Controls */}
      <div style={styles.row}>
        <span style={styles.sectionTitle}>Government</span>
      </div>
      <div style={styles.row}>
        <label style={styles.label}>
          Tax Rate: {taxRate}%
          <input
            type="range"
            min="0"
            max="50"
            value={taxRate}
            onChange={handleTaxRateChange}
            style={styles.slider}
          />
        </label>
      </div>
      <div style={styles.taxInfo}>
        <span>Current: {(currentTaxRate * 100).toFixed(0)}%</span>
        <span>Treasury: ${state?.government?.treasury.toFixed(0) ?? 0}</span>
      </div>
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
    gap: '10px',
  },
  row: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  },
  buttonRow: {
    display: 'flex',
    gap: '4px',
  },
  indicator: {
    width: '10px',
    height: '10px',
    borderRadius: '50%',
  },
  status: {
    fontSize: '13px',
    color: '#666',
  },
  button: {
    padding: '10px 20px',
    border: 'none',
    borderRadius: '4px',
    color: '#fff',
    cursor: 'pointer',
    fontSize: '14px',
    fontWeight: 'bold',
    width: '100%',
  },
  buttonSmall: {
    padding: '6px 12px',
    border: '1px solid #ddd',
    borderRadius: '4px',
    backgroundColor: '#f8f9fa',
    cursor: 'pointer',
    fontSize: '12px',
    flex: 1,
  },
  label: {
    display: 'flex',
    flexDirection: 'column',
    fontSize: '12px',
    color: '#333',
    width: '100%',
  },
  slider: {
    marginTop: '6px',
    width: '100%',
  },
  divider: {
    borderTop: '1px solid #eee',
  },
  sectionTitle: {
    fontSize: '11px',
    color: '#999',
    textTransform: 'uppercase',
    fontWeight: 600,
  },
  taxInfo: {
    display: 'flex',
    justifyContent: 'space-between',
    fontSize: '11px',
    color: '#666',
    padding: '4px 0',
  },
};
