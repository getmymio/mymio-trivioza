import { drawProduct } from './products.js';

export const formats = {
  millionaire: { name: 'Prize Ladder', description: 'Climb 15 steps. Viewers answer A–D or 1–4, and the poll shows their votes.' },
  pointless: { name: 'Low Score', description: 'Name a correct answer that few people would think of. The lowest score wins.' },
  price: { name: 'Price Check', description: 'Guess the reference price. The closest guess without going over wins.' },
  jeopardy: { name: 'Clue Board', description: 'Pick clues from a five-by-five board. Bonus tiles double the points.' },
  america: { name: 'Missing Words', description: 'Fill seven missing words before the timer runs out. Each slot shows a first letter and length.' },
  feud: { name: 'Survey Board', description: 'Find the highest-ranked survey answers. Three misses close the round.' },
  emogenius: { name: 'Emoji Decode', description: 'Name what the emojis represent. The category and letter hints appear as time runs down.' },
};
export const themeNames = {
  CLASSIC_TV_STUDIO: 'Classic TV', NEON_ARCADE: 'Neon Arcade', MODERN_MINIMAL: 'Modern Minimal',
  RETRO_90S_QUIZ: 'Retro Quiz', ANIME_VARIETY_SHOW: 'Variety Show',
};
export const labels = {
  en: ['Get ready','Choose a clue','Chat is open','Answers locked','Answer reveal','Leaderboard','Round','guesses','Answer','Winners','No scores yet','Type A, B, C or D in chat','Guess in chat','In-game price','Rare','Common','Double points','Points'],
  pl: ['Przygotujcie się','Wybierz kategorię','Czat jest otwarty','Koniec odpowiedzi','Czas na odpowiedź','Tabela wyników','Runda','odpowiedzi','Odpowiedź','Zwycięzcy','Brak wyników','Wpisz A, B, C lub D na czacie','Odpowiedz na czacie','Cena w grze','Rzadkie','Popularne','Podwójna stawka','Punkty'],
  de: ['Macht euch bereit','Wähle einen Hinweis','Chat ist offen','Antwortzeit vorbei','Auflösung','Bestenliste','Runde','Antworten','Antwort','Gewinner','Noch keine Punkte','Schreibe A, B, C oder D in den Chat','Rate im Chat','Preis im Spiel','Selten','Häufig','Doppelte Punkte','Punkte'],
  fr: ['Préparez-vous','Choisis un indice','Le chat est ouvert','Réponses closes','La bonne réponse','Classement','Manche','réponses','Réponse','Gagnants','Pas encore de scores','Écris A, B, C ou D dans le chat','Propose une réponse dans le chat','Prix dans le jeu','Rare','Fréquent','Double mise','Points'],
  it: ['Preparatevi','Scegli un indizio','La chat è aperta','Risposte chiuse','La soluzione','Classifica','Turno','risposte','Risposta','Vincitori','Nessun punteggio','Scrivi A, B, C o D in chat','Rispondi in chat','Prezzo nel gioco','Raro','Comune','Doppia posta','Punti'],
  sv: ['Gör er redo','Välj en ledtråd','Chatten är öppen','Svarstiden är slut','Rätt svar','Topplista','Runda','svar','Svar','Vinnare','Inga poäng ännu','Skriv A, B, C eller D i chatten','Gissa i chatten','Pris i spelet','Ovanligt','Vanligt','Dubbel poäng','Poäng'],
  es: ['Preparaos','Elige una pista','El chat está abierto','Respuestas cerradas','La respuesta correcta','Clasificación','Ronda','respuestas','Respuesta','Ganadores','Aún no hay puntuaciones','Escribe A, B, C o D en el chat','Responde en el chat','Precio del juego','Poco común','Frecuente','Doble puntuación','Puntos'],
};
const phaseIndex = { intro:0, board:1, open:2, locked:3, reveal:4, scoreboard:5 };
const missLabels = { en:'Misses', pl:'Pudła', de:'Fehlversuche', fr:'Erreurs', it:'Errori', sv:'Missar', es:'Fallos' };
const flagLabels = { en:'Flag', pl:'Flaga', de:'Flagge', fr:'Drapeau', it:'Bandiera', sv:'Flagga', es:'Bandera' };
const priceLabels = {
  en: ['Shop', 'Reference price', 'Price recorded', 'No shop price for this selection'],
  pl: ['Sklep', 'Cena referencyjna', 'Data odczytu ceny', 'Brak ceny sklepowej dla tego wyboru'],
  de: ['Shop', 'Referenzpreis', 'Preis erfasst am', 'Kein Shoppreis für diese Auswahl'],
  fr: ['Boutique', 'Prix de référence', 'Prix relevé le', 'Aucun prix en boutique pour cette sélection'],
  it: ['Negozio', 'Prezzo di riferimento', 'Prezzo rilevato il', 'Nessun prezzo di negozio per questa selezione'],
  sv: ['Butik', 'Referenspris', 'Pris registrerat', 'Inget butikspris för det här urvalet'],
  es: ['Tienda', 'Precio de referencia', 'Precio registrado el', 'No hay precio de tienda para esta selección'],
};
const safeThemes = new Set(Object.keys(themeNames));
const regionalPair = /^\p{Regional_Indicator}{2}$/u;
const string = value => typeof value === 'string' ? value : typeof value === 'number' ? String(value) : '';
const array = value => Array.isArray(value) ? value : [];

function el(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = string(text);
  return element;
}

function emojiTile(symbol, locale) {
  if (!regionalPair.test(symbol)) return el('span', '', symbol);
  const tile = el('span', '');
  const ns = 'http://www.w3.org/2000/svg';
  const picture = document.createElementNS(ns, 'svg');
  const region = Array.from(symbol, letter => String.fromCharCode(97 + letter.codePointAt(0) - 0x1f1e6)).join('');
  picture.classList.add('emoji-flag');
  picture.setAttribute('role', 'img');
  picture.setAttribute('aria-label', flagLabels[locale] ?? flagLabels.en);
  const flag = document.createElementNS(ns, 'use');
  flag.setAttribute('href', new URL('./flags.svg#flag-' + region, import.meta.url).href);
  picture.append(flag);
  tile.append(picture);
  return tile;
}

function displayedAnswer(answer, question, locale) {
  if (answer === null || answer === undefined) return '';
  if (question.product?.currency && (typeof answer === 'number' || /^\d+(\.\d+)?$/.test(answer))) {
    try {
      return new Intl.NumberFormat(locale, { style: 'currency', currency: question.product.currency }).format(Number(answer));
    } catch { /* Use the locally supplied display value. */ }
  }
  return string(answer);
}

function promptFor(question) {
  const heading = el('h2', 'stage-prompt', question.prompt);
  const length = string(question.prompt).length;
  if (length > 105) heading.style.fontSize = length > 155 ? '2.75cqw' : '3.35cqw';
  return heading;
}

function productPanel(question, phase, locale, words, showShopLink) {
  const product = question.product;
  const [shopLabel, priceLabel, dateLabel, noPrice] = priceLabels[locale] ?? priceLabels.en;
  if (!product) return el('h2', 'stage-prompt', noPrice);

  const revealed = phase === 'reveal';
  const layout = el('div', 'product-stage');
  const picture = el('div', 'product-art');
  picture.append(drawProduct(product));
  const copy = el('div', 'product-copy');
  const brand = string(product.brand);
  const name = string(product.name);
  if (brand && !name.toLowerCase().startsWith(brand.toLowerCase() + ' ')) copy.append(el('p', 'product-brand', brand));
  copy.append(promptFor({ prompt: name }));
  if (product.shop) {
    const shop = el('p', 'product-shop');
    const store = el('strong', '', product.shop);
    if (revealed && showShopLink && product.shop_url) {
      let url;
      try { url = new URL(product.shop_url); } catch { /* Show the saved shop as text. */ }
      if (url?.protocol === 'https:' && !url.username && !url.password) {
        const link = el('a', '', product.shop);
        link.href = url.href;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        store.replaceChildren(link);
      }
    }
    shop.append(el('span', '', shopLabel), store);
    copy.append(shop);
  }
  if (product.description) copy.append(el('p', '', product.description));

  const answer = Number.isInteger(product.price) ? product.price / 100 : question.answer;
  const price = revealed ? displayedAnswer(answer, question, locale) : product.currency;
  if (price) {
    const tag = el('div', 'price-tag', price);
    if (revealed || phase === 'open') tag.append(el('small', '', revealed ? priceLabel : words[12]));
    copy.append(tag);
  }
  if (revealed && price && /^\d{4}-\d\d-\d\d$/.test(product.observed_on ?? '')) {
    const date = new Date(product.observed_on + 'T00:00:00Z');
    if (!Number.isNaN(date.valueOf())) {
      const display = new Intl.DateTimeFormat(locale, { dateStyle: 'medium', timeZone: 'UTC' }).format(date);
      const observed = el('p', 'product-observed', dateLabel + ' ');
      const time = el('time', '', display);
      time.dateTime = product.observed_on;
      observed.append(time);
      copy.append(observed);
    }
  }
  layout.append(picture, copy);
  return layout;
}

function ladderPanel(state, number) {
  const ladder = state.ladder ?? {};
  const list = el('ol', 'stage-ladder');
  list.setAttribute('aria-label', 'Prize ladder');
  for (const [index, prize] of array(ladder.prizes).entries()) {
    const step = index + 1;
    const item = el('li', '');
    item.classList.toggle('safe', array(ladder.safe).includes(step));
    item.classList.toggle('current', step === ladder.step);
    item.append(el('b', '', String(step).padStart(2, '0')), el('span', '', number.format(prize)));
    list.prepend(item);
  }
  return list;
}

function winnerLine(state, words, number) {
  if (state.phase !== 'reveal' || !array(state.winners).length) return null;
  const line = el('p', 'winners', words[9]);
  for (const winner of state.winners.slice(0, 6)) {
    line.append(el('strong', '', (winner.name ?? '') + ' +' + number.format(winner.points ?? 0)));
  }
  return line;
}

export function stage(host, { choose, showShopLink = false } = {}) {
  let key = '';
  let frame, choices, slots, strikes, hint, count, timer, timerValue;
  let deadline = null;
  let seconds = 20;
  let remaining = null;

  function tick(now = Date.now()) {
    if (!deadline || !timer) return;
    const ms = Math.max(0, deadline - now);
    const value = Math.ceil(ms / 1000);
    timer.firstElementChild.value = Math.min(ms, seconds * 1000);
    if (value !== remaining) {
      remaining = value;
      timerValue.textContent = value + 's';
      timer.classList.toggle('urgent', value <= 3);
    }
  }

  function render(state) {
    const config = state.config ?? {};
    const format = formats[config.format] ? config.format : 'millionaire';
    const locale = typeof config.language === 'string' ? config.language : 'en';
    const words = labels[locale] ?? labels.en;
    const number = new Intl.NumberFormat(labels[locale] ? locale : 'en');
    const theme = safeThemes.has(config.theme) ? config.theme : 'CLASSIC_TV_STUDIO';
    const question = state.question ?? {};
    const phase = state.phase;
    const showTimer = phase === 'open' && config.show_timer !== false && Number.isFinite(state.deadline_ms);
    host.hidden = phase === 'idle';
    if (host.hidden) {
      host.replaceChildren(); key = ''; deadline = null; timer = null;
      return;
    }
    host.dataset.theme = theme;
    host.lang = locale;
    const questionKey = format === 'price'
      ? JSON.stringify([question.id, question.product, phase === 'reveal' ? question.answer : null])
      : question.id ?? question.prompt;
    const boardKey = phase === 'board' ? JSON.stringify(state.board) : '';
    const nextKey = [phase, format, locale, state.round, questionKey, state.preview === true, boardKey, showTimer].join('|');
    if (key !== nextKey || !frame) {
      key = nextKey;
      choices = null; slots = null; strikes = null; hint = null; count = null; timer = null; remaining = null;
      frame = el('article', 'stage-frame');
      frame.dataset.format = format; frame.dataset.phase = phase;
      const head = el('header', 'stage-head');
      const name = el('div', 'stage-name');
      name.append(el('span', 'stage-logo', 'Trivioza'), el('span', '', state.format_title ?? formats[format].name));
      const phaseLabel = el('span', 'stage-phase', words[phaseIndex[phase]] ?? words[0]);
      head.append(name, phaseLabel);
      const body = el('section', 'stage-body');
      frame.append(head, body);

      if (phase === 'scoreboard') {
        body.append(el('h2', 'stage-prompt', words[5]));
        const scores = el('ol', 'stage-scores');
        for (const participant of array(state.leaderboard).slice(0, 8)) {
          const item = el('li', 'score-row');
          item.append(el('b', '', participant.name), el('strong', '', number.format(participant.points ?? 0)));
          scores.append(item);
        }
        body.append(scores.firstElementChild ? scores : el('p', 'stage-sub', words[10]));
      } else if (phase === 'board') {
        const board = el('div', 'board');
        const editable = Boolean(choose && !state.preview);
        for (const column of array(state.board)) {
          const lane = el('section', 'clue-column');
          lane.append(el('strong', 'clue-category', column.category));
          for (const cell of array(column.cells)) {
            const tile = el(editable ? 'button' : 'span', 'clue-cell', cell.used ? '—' : number.format(cell.points));
            if (cell.used) tile.classList.add('used');
            if (editable) {
              tile.type = 'button';
              tile.disabled = Boolean(cell.used);
              tile.setAttribute('aria-label', column.category + ', ' + number.format(cell.points));
              tile.addEventListener('click', () => choose(cell.id));
            }
            lane.append(tile);
          }
          board.append(lane);
        }
        body.append(board);
      } else if (format === 'millionaire') {
        const layout = el('div', 'ladder-layout');
        const main = el('div', 'ladder-main');
        main.append(promptFor(question));
        const list = el('ol', 'stage-answers');
        choices = array(question.options).map((choice, index) => {
          const item = el('li', 'choice');
          const bar = el('span', 'poll-bar');
          const percentage = el('span', 'poll-value');
          if (phase === 'reveal' && question.answer === choice) item.classList.add('correct');
          item.append(bar, el('strong', '', String.fromCharCode(65 + index)), el('span', '', choice), percentage);
          list.append(item);
          return { bar, percentage };
        });
        main.append(list);
        layout.append(main, ladderPanel(state, number));
        body.append(layout);
      } else if (format === 'price') {
        body.append(productPanel(question, phase, locale, words, showShopLink));
      } else if (format === 'america' || format === 'feud') {
        body.append(promptFor(question));
        const list = el('ol', 'slots');
        slots = array(question.slots).map((slot, index) => {
          const item = el('li', 'slot');
          const answer = el('span', 'slot-answer');
          const points = el('b', 'slot-points');
          item.append(el('span', 'slot-number', index + 1), answer, points);
          list.append(item);
          return { item, answer, points };
        });
        body.append(list);
      } else if (format === 'emogenius') {
        if (question.prompt) body.append(promptFor(question));
        const emoji = el('div', 'emoji-row');
        const characters = Array.isArray(question.emoji) ? question.emoji :
          (typeof Intl.Segmenter === 'function' ? [...new Intl.Segmenter(locale, { granularity:'grapheme' }).segment(string(question.emoji))].map(row => row.segment).filter(part => part.trim()) : string(question.emoji).match(/\p{Regional_Indicator}{2}|\S/gu) ?? []);
        for (const symbol of characters.slice(0, 6)) emoji.append(emojiTile(symbol, locale));
        hint = el('p', 'hint');
        body.append(emoji, hint);
      } else {
        if (format === 'jeopardy' && (question.category || question.points)) {
          const stake = question.daily_double ? words[16] : number.format(question.points ?? 0) + ' ' + words[17].toLowerCase();
          body.append(el('p', 'stage-sub', [question.category, stake].filter(Boolean).join(' · ')));
        }
        body.append(promptFor(question));
        if (format === 'pointless') {
          const scale = el('div', 'rarity');
          const meter = el('div', 'rarity-meter');
          const examples = array(question.answers).filter(answer => Number.isFinite(answer.points));
          const best = examples.find(answer => answer.text === state.winners?.[0]?.detail);
          if (phase === 'reveal' && best) {
            const marker = el('i', '');
            marker.style.left = Math.min(Math.max(best.points, 0), 100) + '%';
            meter.append(marker);
          }
          scale.append(el('span', '', '0 · ' + words[14]), meter, el('span', '', words[15] + ' · 100'));
          body.append(scale);
          if (phase === 'reveal' && examples.length) {
            const exampleRow = el('div', 'rarity-examples');
            const selected = best ? [best, ...examples.filter(answer => answer !== best)] : examples;
            for (const answer of selected.slice(0, 4)) exampleRow.append(el('span', 'stage-chip', answer.text + ' · ' + answer.points));
            if (state.busts) exampleRow.append(el('span', 'stage-chip', (missLabels[locale] ?? missLabels.en) + ' · ' + number.format(state.busts)));
            body.append(exampleRow);
          }
        }
      }

      if (phase === 'reveal' && !['price', 'america', 'feud', 'pointless'].includes(format)) {
        const answer = displayedAnswer(question.answer, question, locale);
        if (answer) {
          const line = el('p', 'answer-reveal');
          line.append(el('small', '', words[8]), el('span', '', answer));
          body.append(line);
        }
      }
      const winners = winnerLine(state, words, number);
      if (winners) body.append(winners);

      const foot = el('footer', 'stage-foot');
      count = el('span', 'stage-round');
      foot.append(count);
      if (format === 'feud' && ['intro', 'open', 'locked', 'reveal'].includes(phase)) {
        strikes = el('div', 'strikes');
        for (let index = 0; index < 3; index++) strikes.append(el('span', 'strike', '×'));
        foot.append(strikes);
      }
      if (showTimer) {
        timer = el('div', 'countdown');
        const progress = el('progress', '');
        progress.setAttribute('aria-label', 'Answer time remaining');
        timerValue = el('span', '');
        timer.append(progress, timerValue);
        foot.append(timer);
      } else if (phase === 'intro') {
        foot.append(el('span', '', format === 'millionaire' ? words[11] : words[12]));
      }
      frame.append(foot);
      host.replaceChildren(frame);
    }
    deadline = showTimer ? state.deadline_ms : null;
    seconds = Number.isFinite(config.seconds) && config.seconds > 0 ? config.seconds : 20;
    if (timer) timer.firstElementChild.max = seconds * 1000;
    if (count) count.textContent = words[6] + ' ' + number.format(state.round ?? 0) + (phase === 'open' ? '  ·  ' + number.format(state.answered ?? 0) + ' ' + words[7] : '');
    if (hint) hint.textContent = [string(question.hint || question.category), string(question.mask)].filter(Boolean).join('  ·  ');
    if (choices) {
      choices.forEach(({ bar, percentage }, index) => {
        const amount = Number(state.poll?.[index]);
        const value = Number.isFinite(amount) ? Math.min(Math.max(amount, 0), 100) : 0;
        const visible = array(state.poll).length > 0 && (state.answered > 0 || phase === 'reveal');
        bar.style.width = visible ? value + '%' : '0%';
        percentage.textContent = visible ? Math.round(value) + '%' : '';
      });
    }
    if (slots) {
      slots.forEach(({ item, answer, points }, index) => {
        const slot = question.slots?.[index];
        if (!slot) return;
        if (slot.answer && !item.classList.contains('solved')) {
          item.classList.add('solved');
          if (phase === 'open' || phase === 'reveal') item.classList.add('flipped');
        }
        answer.textContent = slot.answer || slot.mask || '••••••';
        points.textContent = slot.answer && Number.isFinite(slot.points) ? number.format(slot.points) : '';
      });
    }
    if (strikes) {
      strikes.setAttribute('aria-label', String(state.strikes ?? 0) + ' of 3 strikes');
      for (const [index, mark] of [...strikes.children].entries()) mark.classList.toggle('on', index < (state.strikes ?? 0));
    }
    tick();
  }

  return {
    render, tick,
    clear() { key = ''; deadline = null; host.hidden = true; host.replaceChildren(); },
  };
}
