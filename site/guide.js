import { stage } from './stage.js';
import { rehearsal } from './rehearsal.js';

const welcomeKey = 'trivioza.quick-guide.v1.seen';
const phaseHints = {
  board: 'The practice round picks an unused clue.',
  intro: 'Read the question before the answer window opens.',
  open: 'Chat is open. A practice viewer will send an answer.',
  locked: 'Answers are locked. The reveal is next.',
  reveal: 'The answer is revealed and the practice score is ready.',
  scoreboard: 'Test complete. Replay this round or return to your show settings.',
};

export function setupGuide(getExample) {
  const dialog = document.getElementById('guide');
  const welcome = document.getElementById('guide-welcome');
  const reopen = document.getElementById('guide-open');
  const advance = document.getElementById('guide-advance');
  const playback = document.getElementById('guide-playback');
  const hint = document.getElementById('guide-step');
  const demo = stage(document.getElementById('guide-screen'), { showShopLink: true });
  let test;
  let steps = [];
  let step;
  let clock;
  let endsAt;
  let remaining;
  let answered;
  let paused;
  let seen = false;
  let opener = reopen;
  let destination;

  try { seen = localStorage.getItem(welcomeKey) === '1'; }
  catch { /* The guide remains available without browser storage. */ }

  function hideWelcome() {
    seen = true;
    welcome.hidden = true;
    try { localStorage.setItem(welcomeKey, '1'); }
    catch { /* Keep the prompt dismissed in this tab. */ }
  }

  function stopClock() {
    clearInterval(clock);
    clock = undefined;
  }

  function renderDemo() {
    const { phase } = steps[step];
    const done = phase === 'scoreboard';
    const playable = Boolean(test.answer);
    const left = paused ? remaining : Math.max(0, endsAt - performance.now());
    const deadline = phase === 'open' ? Date.now() + left : null;
    demo.render(test.state(phase, answered, deadline));
    const instruction = !playable ? 'Choose a market and category with a saved shop price to practise Price Check.' :
      phase === 'open' && answered ? `Practice viewer answered “${test.answer}”.` : phaseHints[phase];
    hint.textContent = paused && !done ? 'Paused. ' + instruction : instruction;
    playback.hidden = !playable;
    advance.hidden = !playable;
    playback.textContent = done ? 'Replay test' : paused ? 'Resume' : 'Pause';
    if (done && document.activeElement === advance) playback.focus();
    advance.disabled = done;
  }

  function enter(index) {
    step = index;
    const { phase, duration } = steps[step];
    if (phase === 'locked') answered = Boolean(test.answer);
    remaining = duration;
    endsAt = performance.now() + remaining;
    if (phase === 'scoreboard' || !test.answer) stopClock();
    else if (!paused && !clock) clock = setInterval(tick, 120);
    renderDemo();
  }

  function tick() {
    if (!dialog.open) return stopClock();
    const { phase, duration } = steps[step];
    const left = endsAt - performance.now();
    if (left <= 0) enter(step + 1);
    else if (phase === 'open' && test.answer && !answered && duration - left >= Math.min(1800, duration / 2)) {
      answered = true;
      renderDemo();
    } else if (phase === 'open') demo.tick();
  }

  function replay() {
    stopClock();
    paused = false;
    answered = false;
    enter(0);
  }

  for (const button of document.querySelectorAll('[data-open-guide]')) {
    button.addEventListener('click', () => {
      opener = button;
      destination = undefined;
      const example = getExample();
      test = rehearsal(example);
      const answerDuration = (Number(example.config.seconds) || 20) * 1000;
      steps = test.answer ? [
        ...(example.phase === 'board' ? [{ phase: 'board', duration: 1700 }] : []),
        { phase: 'intro', duration: 1700 },
        { phase: 'open', duration: answerDuration },
        { phase: 'locked', duration: 1100 },
        { phase: 'reveal', duration: 2600 },
        { phase: 'scoreboard', duration: 0 },
      ] : [{ phase: 'intro', duration: 0 }];
      dialog.showModal();
      replay();
      hideWelcome();
    });
  }

  advance.addEventListener('click', () => {
    if (step < steps.length - 1) enter(step + 1);
  });
  playback.addEventListener('click', () => {
    if (steps[step].phase === 'scoreboard') return replay();
    if (paused) {
      paused = false;
      endsAt = performance.now() + remaining;
      clock = setInterval(tick, 120);
    } else {
      remaining = Math.max(0, endsAt - performance.now());
      paused = true;
      stopClock();
    }
    renderDemo();
  });
  document.getElementById('guide-dismiss').addEventListener('click', () => {
    hideWelcome();
    reopen.focus();
  });

  for (const link of dialog.querySelectorAll('[data-guide-jump]')) {
    link.addEventListener('click', () => {
      destination = document.getElementById(link.hash.slice(1));
      dialog.close();
    });
  }
  dialog.addEventListener('close', () => {
    stopClock();
    demo.clear();
    const target = destination ?? (welcome.contains(opener) ? reopen : opener);
    target.focus({ preventScroll: !destination });
  });
  return idleAndReady => { welcome.hidden = seen || !idleAndReady; };
}
