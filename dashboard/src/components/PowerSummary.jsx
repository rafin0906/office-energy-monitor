export function PowerSummary({ usage }) {
  const rooms = usage?.rooms || [];
  const total = usage?.total_current_watts || 0;
  const max = Math.max(1, ...rooms.map((room) => room.current_watts));

  return (
    <section className="panel power-panel">
      <div className="panel-title">
        <h2>Live Power Consumption</h2>
        <span>{total}W right now</span>
      </div>
      <div className="meter">
        <div className="meter-fill" style={{ width: `${Math.min(100, (total / 500) * 100)}%` }} />
      </div>
      <div className="room-usage-bars">
        {rooms.map((room) => (
          <div key={room.room_id} className="usage-row">
            <span>{room.room_name}</span>
            <div className="bar"><div style={{ width: `${(room.current_watts / max) * 100}%` }} /></div>
            <strong>{room.current_watts}W</strong>
          </div>
        ))}
      </div>
    </section>
  );
}
