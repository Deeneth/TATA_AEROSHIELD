import { useState, useEffect } from 'react';
import * as api from '../services/api';

export function useTelemetry() {
  const [latest, setLatest] = useState(null);
  const [history, setHistory] = useState([]);
  const [events, setEvents] = useState([]);
  const [isLive, setIsLive] = useState(false);

  useEffect(() => {
    let ws = null;
    let active = true;

    async function init() {
      // Fetch initial state, history, and events
      const [latestState, historyData, eventsData] = await Promise.all([
        api.getLatestState(),
        api.getHistory(),
        api.getEvents()
      ]);

      if (!active) return;

      if (latestState) {
        setLatest(latestState);
        setIsLive(true);
      }
      if (historyData) {
        setHistory(historyData);
      }
      if (eventsData) {
        setEvents(eventsData);
      }

      // Subscribe to WebSocket for real-time updates
      ws = api.subscribeTelemetry((data) => {
        if (!active) return;
        setLatest(data);
        setIsLive(true);

        // Prepend / append the new state to history for rolling charts
        setHistory((prev) => {
          if (!prev || prev.length === 0) return [data];
          const updated = [...prev, data];
          if (updated.length > 60) {
            updated.shift();
          }
          return updated;
        });
      });
    }

    init();

    return () => {
      active = false;
      if (ws) {
        try {
          ws.close();
        } catch {
          // ignore
        }
      }
    };
  }, []);

  return {
    latest,
    history,
    events,
    isLive
  };
}
