function roomDevices(devices, roomId, type) {
  return devices.filter((device) => device.room_id === roomId && device.type === type);
}

export function OfficeMap({ rooms, devices, alertsByRoom }) {
  return (
    <section className="panel office-map-panel">
      <div className="panel-title">
        <h2>Top-view Office Layout</h2>
        <span>Lights glow, fans spin</span>
      </div>
      <div className="office-map">
        {rooms.map((room) => {
          const lights = roomDevices(devices, room.room_id, 'light');
          const fans = roomDevices(devices, room.room_id, 'fan');
          const hasAlert = alertsByRoom.has(room.room_id);
          return (
            <div key={room.room_id} className={`map-room ${hasAlert ? 'has-alert' : ''}`}>
              <div className="map-room-title">
                <strong>{room.room_name}</strong>
                <span>{room.current_watts}W</span>
              </div>
              <div className="desk-row">
                <div className="desk" />
                <div className="desk" />
              </div>
              <div className="map-lights">
                {lights.map((light) => <span key={light.id} className={`light ${light.status}`} />)}
              </div>
              <div className="map-fans">
                {fans.map((fan) => <span key={fan.id} className={`fan ${fan.status}`}>✣</span>)}
              </div>
              {hasAlert ? <span className="map-alert-badge">⚠ Alert</span> : null}
            </div>
          );
        })}
      </div>
    </section>
  );
}
