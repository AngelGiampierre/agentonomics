import { useWebSocket } from './hooks/useWebSocket';
import { SimulationCanvas } from './components/SimulationCanvas';
import { Controls } from './components/Controls';
import { MetricsPanel } from './components/MetricsPanel';

const CANVAS_WIDTH = 600;
const CANVAS_HEIGHT = 500;

export default function App() {
  const { start, pause, setSpeed, addAgent, addAgents, addFood, setTaxRate } = useWebSocket();

  const handleCanvasClick = (x: number, y: number) => {
    // Click en canvas agrega un agente en esa posición
    addAgent(x, y);
  };

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={styles.title}>EconSim</h1>
        <p style={styles.subtitle}>Simulación económica multi-agente</p>
      </header>

      <main style={styles.main}>
        <div style={styles.leftPanel}>
          <Controls
            onStart={start}
            onPause={pause}
            onSpeedChange={setSpeed}
            onAddAgent={() => addAgent()}
            onAddAgents={addAgents}
            onAddFood={addFood}
            onSetTaxRate={setTaxRate}
          />
        </div>

        <div style={styles.centerPanel}>
          <SimulationCanvas
            width={CANVAS_WIDTH}
            height={CANVAS_HEIGHT}
            onCanvasClick={handleCanvasClick}
          />
          <p style={styles.hint}>Click en el canvas para agregar agentes</p>
        </div>

        <div style={styles.rightPanel}>
          <MetricsPanel />
        </div>
      </main>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  container: {
    minHeight: '100vh',
    backgroundColor: '#f0f2f5',
    fontFamily: 'system-ui, -apple-system, sans-serif',
  },
  header: {
    padding: '16px 24px',
    backgroundColor: '#fff',
    borderBottom: '1px solid #e0e0e0',
  },
  title: {
    margin: 0,
    fontSize: '24px',
    fontWeight: 600,
    color: '#333',
  },
  subtitle: {
    margin: '4px 0 0',
    fontSize: '14px',
    color: '#666',
  },
  main: {
    display: 'flex',
    padding: '24px',
    gap: '24px',
    maxWidth: '1400px',
    margin: '0 auto',
  },
  leftPanel: {
    width: '200px',
    flexShrink: 0,
  },
  centerPanel: {
    display: 'flex',
    flexDirection: 'column',
    alignItems: 'center',
    gap: '8px',
  },
  rightPanel: {
    width: '320px',
    flexShrink: 0,
  },
  hint: {
    fontSize: '12px',
    color: '#999',
    margin: 0,
  },
};
