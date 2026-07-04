export function ConnectionStatus({ connected, error }) {
  return (
    <div className={`connection ${connected ? 'connected' : 'disconnected'}`}>
      <span className="pulse-dot" />
      <div>
        <strong>{connected ? 'Live' : 'Disconnected'}</strong>
        <small>{error || (connected ? 'WebSocket streaming' : 'Trying to reconnect')}</small>
      </div>
    </div>
  );
}
