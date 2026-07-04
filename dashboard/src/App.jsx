import { Activity, AlertTriangle, Bot, Gauge, Zap } from 'lucide-react';
import { triggerDemoAfterHours, triggerDemoAllOnLong } from './api/client.js';
import { AlertsPanel } from './components/AlertsPanel.jsx';
import { ConnectionStatus } from './components/ConnectionStatus.jsx';
import { DeviceStatusPanel } from './components/DeviceStatusPanel.jsx';
import { OfficeMap } from './components/OfficeMap.jsx';
import { PowerSummary } from './components/PowerSummary.jsx';
import { RoomCard } from './components/RoomCard.jsx';
import { useLiveOfficeState } from './hooks/useLiveOfficeState.js';

export default function App() {
  const { state, connected, error, reload } = useLiveOfficeState();
  const alertsByRoom = new Map();
  state.alerts?.forEach((alert) => alertsByRoom.set(alert.room_id, alert));

  const handleDemo = async (type) => {
    try {
      if (type === 'after') await triggerDemoAfterHours();
      if (type === 'long') await triggerDemoAllOnLong();
      await reload();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <main className="app-shell">
      <header className="hero-card">
        <div>
          <p className="eyebrow">Hackathon Control Center</p>
          <h1>Office Energy Monitor</h1>
          <p className="subtitle">
            Live lights, fans, power usage, and alerts from one shared backend.
          </p>
        </div>
        <ConnectionStatus connected={connected} error={error} />
      </header>

      <section className="quick-stats">
        <div className="stat-card">
          <Gauge />
          <div>
            <span>Total Power</span>
            <strong>{state.usage?.total_current_watts ?? 0}W</strong>
          </div>
        </div>
        <div className="stat-card">
          <Zap />
          <div>
            <span>Today</span>
            <strong>{state.usage?.today_estimated_kwh ?? 0} kWh</strong>
          </div>
        </div>
        <div className="stat-card">
          <AlertTriangle />
          <div>
            <span>Active Alerts</span>
            <strong>{state.alerts?.length ?? 0}</strong>
          </div>
        </div>
        <div className="stat-card">
          <Activity />
          <div>
            <span>Devices</span>
            <strong>{state.device_count ?? state.devices?.length ?? 0}</strong>
          </div>
        </div>
      </section>

      <section className="demo-actions">
        <button onClick={() => handleDemo('after')}>Trigger after-hours alert</button>
        <button onClick={() => handleDemo('long')}>Trigger all-on 2h alert</button>
        <span><Bot size={16} /> Try Discord: !status, !room work2, !usage</span>
      </section>

      <PowerSummary usage={state.usage} />

      <section className="main-grid">
        <OfficeMap rooms={state.rooms || []} devices={state.devices || []} alertsByRoom={alertsByRoom} />
        <AlertsPanel alerts={state.alerts || []} />
      </section>

      <section className="room-grid">
        {(state.rooms || []).map((room) => (
          <RoomCard key={room.room_id} room={room} alert={alertsByRoom.get(room.room_id)} />
        ))}
      </section>

      <DeviceStatusPanel devices={state.devices || []} />
    </main>
  );
}
