/**
 * Hook for managing WebSocket connection with backend.
 */

import { useEffect, useRef, useCallback } from 'react';
import { useSimulationStore } from '../stores/simulation';
import type { SimulationState, WebSocketCommand } from '../types/simulation';

const WS_URL = 'ws://localhost:8000/ws';

export function useWebSocket() {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<number>();

  const { setState, setConnected } = useSimulationStore();

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    const ws = new WebSocket(WS_URL);

    ws.onopen = () => {
      console.log('WebSocket connected');
      setConnected(true);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        // Ignore pings and acks
        if (data.type === 'ping' || data.type === 'ack') {
          return;
        }

        // If it has agents, it's a complete state
        if (data.agents !== undefined) {
          setState(data as SimulationState);
        }
      } catch (e) {
        console.error('Error parsing WebSocket message:', e);
      }
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      setConnected(false);

      // Reconnect after 2 seconds
      reconnectTimeoutRef.current = window.setTimeout(() => {
        connect();
      }, 2000);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    wsRef.current = ws;
  }, [setState, setConnected]);

  const sendCommand = useCallback((command: WebSocketCommand) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(command));
    }
  }, []);

  const start = useCallback(() => {
    sendCommand({ action: 'start' });
  }, [sendCommand]);

  const pause = useCallback(() => {
    sendCommand({ action: 'pause' });
  }, [sendCommand]);

  const setSimSpeed = useCallback(
    (newSpeed: number) => {
      sendCommand({ action: 'speed', value: newSpeed });
    },
    [sendCommand]
  );

  const addAgent = useCallback(
    (x?: number, y?: number) => {
      sendCommand({ action: 'add_agent', x, y });
    },
    [sendCommand]
  );

  const addAgents = useCallback(
    (count: number) => {
      sendCommand({ action: 'add_agents', count });
    },
    [sendCommand]
  );

  const addFood = useCallback(
    (amount: number = 10) => {
      sendCommand({ action: 'add_food', amount });
    },
    [sendCommand]
  );

  const setTaxRate = useCallback(
    (rate: number) => {
      sendCommand({ action: 'set_tax_rate', rate });
    },
    [sendCommand]
  );

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      wsRef.current?.close();
    };
  }, [connect]);

  return {
    start,
    pause,
    setSpeed: setSimSpeed,
    addAgent,
    addAgents,
    addFood,
    setTaxRate,
    sendCommand,
  };
}
