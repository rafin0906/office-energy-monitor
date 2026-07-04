export function RoomCard({ room, alert }) {
  return (
    <article className={`room-card ${alert ? 'room-alert' : ''}`}>
      <div className="room-card-top">
        <div>
          <h3>{room.room_name}</h3>
          <p>{room.purpose}</p>
        </div>
        <strong>{room.current_watts}W</strong>
      </div>
      <div className="room-metrics">
        <span>{room.fans_on} fans ON</span>
        <span>{room.lights_on} lights ON</span>
        <span>{room.devices_on}/{room.total_devices} active</span>
      </div>
      {alert ? <p className="inline-alert">⚠ {alert.message}</p> : <p className="quiet">No active alert</p>}
    </article>
  );
}
