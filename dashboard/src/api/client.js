export const HTTP_URL = import.meta.env.VITE_BACKEND_HTTP_URL || 'http://localhost:8000';
export const WS_URL = import.meta.env.VITE_BACKEND_WS_URL || 'ws://localhost:8000';

export async function fetchState() {
  const response = await fetch(`${HTTP_URL}/api/state`);
  if (!response.ok) throw new Error(`Backend returned ${response.status}`);
  return response.json();
}

export async function triggerDemoAfterHours() {
  const response = await fetch(`${HTTP_URL}/api/demo/after-hours`, { method: 'POST' });
  if (!response.ok) throw new Error(`Backend returned ${response.status}`);
  return response.json();
}

export async function triggerDemoAllOnLong() {
  const response = await fetch(`${HTTP_URL}/api/demo/all-on-long`, { method: 'POST' });
  if (!response.ok) throw new Error(`Backend returned ${response.status}`);
  return response.json();
}

export async function toggleDevice(deviceId) {
  const response = await fetch(`${HTTP_URL}/api/devices/${deviceId}/toggle`, { method: 'POST' });
  if (!response.ok) throw new Error(`Backend returned ${response.status}`);
  return response.json();
}
