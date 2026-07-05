const API_BASE = 'http://localhost:8000/api';
const WS_BASE = 'ws://localhost:8000/ws';

export async function getLatestState() {
  try {
    const res = await fetch(`${API_BASE}/state/latest`);
    if (!res.ok) return null;
    return await res.json();
  } catch (error) {
    console.error('Error fetching latest state:', error);
    return null;
  }
}

export async function getHistory(limit = 60) {
  try {
    const res = await fetch(`${API_BASE}/history?limit=${limit}`);
    if (!res.ok) return null;
    return await res.json();
  } catch (error) {
    console.error('Error fetching history:', error);
    return null;
  }
}

export async function getEvents(limit = 50) {
  try {
    const res = await fetch(`${API_BASE}/events?limit=${limit}`);
    if (!res.ok) return null;
    return await res.json();
  } catch (error) {
    console.error('Error fetching events:', error);
    return null;
  }
}

export function subscribeTelemetry(onMessage) {
  try {
    const ws = new WebSocket(`${WS_BASE}/telemetry`);
    
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onMessage(data);
      } catch (err) {
        console.error('Error parsing WebSocket message:', err);
      }
    };
    
    ws.onerror = (err) => {
      console.error('WebSocket error:', err);
    };
    
    return ws;
  } catch (error) {
    console.error('Error subscribing to WebSocket:', error);
    return null;
  }
}
