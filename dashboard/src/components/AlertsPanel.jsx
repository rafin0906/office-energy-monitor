function formatTime(value) {
  if (!value) return '';
  return new Date(value).toLocaleString();
}

export function AlertsPanel({ alerts }) {
  return (
    <section className="panel alerts-panel">
      <div className="panel-title">
        <h2>Active Alerts</h2>
        <span>{alerts.length} active</span>
      </div>
      {alerts.length === 0 ? (
        <div className="empty-state">No abnormal energy usage right now.</div>
      ) : (
        <div className="alert-list">
          {alerts.map((alert) => (
            <article key={alert.id} className={`alert-item ${alert.severity}`}>
              <strong>{alert.room_name}</strong>
              <p>{alert.message}</p>
              <small>{formatTime(alert.created_at)}</small>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
