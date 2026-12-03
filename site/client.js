const api = '/api/trivioza';
const headers = { 'Content-Type': 'application/json', 'X-Mymio-Launchpad': '1' };

async function request(path, init) {
  const response = await fetch(api + path, { cache: 'no-store', ...init });
  let data;
  try { data = await response.json(); } catch { /* Keep network errors readable. */ }
  if (!response.ok) {
    throw new Error(typeof data?.detail === 'string' ? data.detail :
      response.status === 404 ? 'Trivioza could not connect. Open it through Mymio Extensions.' :
        'Mymio could not complete that action.');
  }
  if (!data || typeof data !== 'object') throw new Error('Mymio returned an unreadable response.');
  return data;
}

export const readCatalog = () => request('/catalog');
export const control = (action, payload = {}) => request('/control', {
  method: 'POST', headers, body: JSON.stringify({ action, payload }),
});
export const simulate = (user, text) => request('/simulate', {
  method: 'POST', headers, body: JSON.stringify({ user, text }),
});
export const refreshPrices = () => request('/prices/refresh', {
  method: 'POST', headers,
});

export function connect(onState, onStatus, { broadcast = false } = {}) {
  let socketPath = broadcast ? '/trivioza/ws' : '/ws/trivioza';
  const statePath = broadcast ? '/trivioza/state' : api + '/state';
  let socket;
  let timer;
  let delay = 650;
  let revision = -1;
  let closed = false;
  let socketReady = false;

  function accept(value, fresh = false) {
    const state = value?.state ?? value;
    if (!state || typeof state.phase !== 'string') return;
    if (Number.isFinite(state.revision)) {
      if (!fresh && state.revision <= revision) return;
      revision = state.revision;
    }
    onState(state);
  }

  function stop() {
    closed = true;
    clearTimeout(timer);
    if (socket?.readyState < WebSocket.CLOSING) socket.close();
  }

  function schedule() {
    if (closed) return;
    onStatus(revision < 0 ? 'offline' : 'reconnecting');
    timer = setTimeout(open, delay);
    delay = Math.min(delay * 1.8, 8000);
  }

  function open() {
    if (closed) return;
    const url = new URL(socketPath, location.href);
    url.protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    let fresh = true;
    try { socket = new WebSocket(url); } catch { schedule(); return; }
    socket.addEventListener('message', event => {
      let state;
      try { state = JSON.parse(event.data); } catch { return; }
      if (typeof (state?.state ?? state)?.phase !== 'string') return;
      if (fresh) {
        socketReady = true;
        onStatus('online');
        delay = 650;
      }
      accept(state, fresh);
      fresh = false;
    });
    socket.addEventListener('close', schedule, { once: true });
  }

  const initial = fetch(statePath, { cache: 'no-store' })
    .then(response => {
      if (broadcast && !socketReady && [404, 405].includes(response.status)) {
        socketPath = '/ws/trivioza';
        if (socket?.readyState < WebSocket.CLOSING) socket.close();
        return request('/state');
      }
      return response.ok ? response.json() : null;
    })
    .then(state => accept(state)).catch(() => {});
  open();
  return { accept, initial, stop };
}
