import { toggleDevice } from '../api/client.js';

function groupByRoom(devices) {
  return devices.reduce((acc, device) => {
    if (!acc[device.room_id]) acc[device.room_id] = { roomName: device.room_name, devices: [] };
    acc[device.room_id].devices.push(device);
    return acc;
  }, {});
}

export function DeviceStatusPanel({ devices }) {
  const grouped = groupByRoom(devices);

  const onToggle = async (deviceId) => {
    try {
      await toggleDevice(deviceId);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <section className="panel">
      <div className="panel-title">
        <h2>Live Device Status</h2>
        <span>{devices.length} devices</span>
      </div>
      <div className="device-groups">
        {Object.entries(grouped).map(([roomId, group]) => (
          <div className="device-group" key={roomId}>
            <h3>{group.roomName}</h3>
            <div className="device-grid">
              {group.devices.map((device) => (
                <button key={device.id} className={`device-chip ${device.status}`} onClick={() => onToggle(device.id)}>
                  <span>{device.type === 'fan' ? '🌀' : '💡'} {device.name}</span>
                  <strong>{device.status.toUpperCase()}</strong>
                  <small>{device.current_watts}W</small>
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
