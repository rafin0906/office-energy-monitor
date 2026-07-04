import { useCallback, useEffect, useRef, useState } from 'react';
import { fetchState, WS_URL } from '../api/client.js';

const initialState = {
  devices: [],
  rooms: [],
  usage: { total_current_watts: 0, today_estimated_kwh: 0, rooms: [] },
  alerts: [],
  timestamp: null,
  device_count: 0,
};

export function useLiveOfficeState() {
  const [state, setState] = useState(initialState);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState(null);
  const retryTimer = useRef(null);
  const socketRef = useRef(null);

  const loadInitial = useCallback(async () => {
    try {
      const data = await fetchState();
      setState(data);
      setError(null);
    } catch (err) {
      setError(err.message);
    }
  }, []);

  const connect = useCallback(() => {
    if (socketRef.current) socketRef.current.close();
    const socket = new WebSocket(`${WS_URL}/ws/live`);
    socketRef.current = socket;

    socket.onopen = () => {
      setConnected(true);
      setError(null);
    };

    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        setState(payload);
      } catch (err) {
        setError('Could not parse live update');
      }
    };

    socket.onerror = () => {
      setConnected(false);
      setError('Live connection error');
    };

    socket.onclose = () => {
      setConnected(false);
      retryTimer.current = setTimeout(connect, 2500);
    };
  }, []);

  useEffect(() => {
    loadInitial();
    connect();
    return () => {
      if (retryTimer.current) clearTimeout(retryTimer.current);
      if (socketRef.current) socketRef.current.close();
    };
  }, [connect, loadInitial]);

  return { state, connected, error, reload: loadInitial };
}
