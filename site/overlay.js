import { connect } from './client.js';
import { stage } from './stage.js';
import { playSound, unlockSound } from './sound.js';

const stageElement = document.querySelector('#broadcast');
const output = stage(stageElement);
const query = new URLSearchParams(location.search);
const sizes = { '1280x720': [1280, 720], '1920x1080': [1920, 1080] };
const size = sizes[query.get('size')];
if (size) {
  document.body.style.setProperty('--broadcast-width', size[0] + 'px');
  document.body.style.setProperty('--broadcast-height', size[1] + 'px');
}
const sound = query.get('sound') === '1';
const level = Number(query.get('level'));
const volume = query.has('level') && Number.isFinite(level) ? Math.max(0, Math.min(50, level)) / 100 : .2;
let current;
let disconnected = null;
let ticking;

function tick() {
  if (current?.phase === 'open' && !document.hidden) output.tick();
}

const stateConnection = connect(state => {
  clearTimeout(disconnected);
  disconnected = null;
  if (sound && current && (state.phase !== current.phase || state.round !== current.round)) {
    void playSound(state.phase, volume);
  }
  current = state;
  output.render(state);
  if (state.phase === 'open' && !ticking) ticking = setInterval(tick, 140);
  if (state.phase !== 'open' && ticking) { clearInterval(ticking); ticking = null; }
}, status => {
  if (status === 'online') return;
  if (disconnected === null) disconnected = setTimeout(() => {
    output.clear();
    clearInterval(ticking);
    ticking = null;
    current = null;
    disconnected = null;
  }, 10000);
}, { broadcast: !new URL(import.meta.url).pathname.startsWith('/live/trivioza/') });

if (sound) document.addEventListener('pointerdown', () => { void unlockSound(); }, { once:true });
window.addEventListener('pagehide', event => {
  if (event.persisted) return;
  stateConnection.stop();
  clearInterval(ticking);
  clearTimeout(disconnected);
});
