let context;
const patterns = {
  intro: [[293.66,0,.15],[369.99,.10,.14],[440,.21,.28]],
  open: [[440,0,.12],[659.25,.12,.24]],
  locked: [[330,0,.13],[261.63,.10,.18]],
  reveal: [[392,0,.17],[523.25,.12,.18],[659.25,.25,.36]],
  scoreboard: [[392,0,.20],[493.88,.11,.19],[587.33,.23,.40],[783.99,.37,.38]],
};

export async function unlockSound() {
  if (!('AudioContext' in window)) return false;
  try {
    context ??= new AudioContext();
    // In OBS an interaction may be required to activate sound.
    if (context.state === 'suspended' && !navigator.userActivation?.isActive) return false;
    if (context.state === 'suspended') await context.resume();
    return context.state === 'running';
  } catch { return false; }
}

export async function playSound(phase, volume = .2) {
  if (!patterns[phase] || !Number.isFinite(volume) || volume <= 0 || !await unlockSound()) return false;
  try {
    const now = context.currentTime + .025;
    const level = Math.max(.0001, Math.min(volume, .5)) * .31;
    for (const [frequency, offset, length] of patterns[phase]) {
      const oscillator = context.createOscillator();
      const envelope = context.createGain();
      const start = now + offset;
      oscillator.type = 'sine';
      oscillator.frequency.value = frequency;
      envelope.gain.setValueAtTime(.0001, start);
      envelope.gain.exponentialRampToValueAtTime(level, start + .024);
      envelope.gain.exponentialRampToValueAtTime(.0001, start + length);
      oscillator.connect(envelope).connect(context.destination);
      oscillator.start(start);
      oscillator.stop(start + length + .015);
      oscillator.addEventListener('ended', () => { oscillator.disconnect(); envelope.disconnect(); }, { once:true });
    }
    return true;
  } catch { return false; }
}
