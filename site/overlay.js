import { connect } from './client.js';
import { stage } from './stage.js';
import { playSound } from './sound.js';

const stageElement = document.querySelector('#broadcast');
const output = stage(stageElement);
const query = new URLSearchParams(location.search);
const sound = query.get('sound') === '1';
const level = Number(query.get('level'));
const volume = query.has('level') && Number.isFinite(level) ? Math.max(0, Math.min(50, level)) / 100 : .2;
let current;
let disconnected;
let ticking;

function tick() {
  if (current?.phase === 'open' && !document.hidden) output.tick();
}

const stateConnection = connect(state => {
  clearTimeout(disconnected);
  if (sound && current && (state.phase !== current.phase || state.round !== current.round)) {
    void playSound(state.phase, volume);
  }
  current = state;
  output.render(state);
  if (state.phase === 'open' && !ticking) ticking = setInterval(tick, 140);
  if (state.phase !== 'open' && ticking) { clearInterval(ticking); ticking = null; }
}, status => {
  if (status === 'online') return;
  if (!disconnected) disconnected = setTimeout(() => { output.clear(); disconnected = null; }, 10000);
});

if (sound) document.addEventListener('pointerdown', () => { void playSound('intro', volume); }, { once:true });
window.addEventListener('pagehide', event => {
  if (event.persisted) return;
  stateConnection.stop();
  clearInterval(ticking);
  clearTimeout(disconnected);
});
