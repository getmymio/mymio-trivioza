import { connect, control, readCatalog, refreshPrices, simulate } from './client.js';
import { setupGuide } from './guide.js';
import { formats, stage, themeNames } from './stage.js';
import { playSound } from './sound.js';

const byId = id => document.getElementById(id);
const text = (id, value) => { byId(id).textContent = value; };
const host = byId('settings');
const field = name => host.elements.namedItem(name);
const named = { en:'English', pl:'Polski', de:'Deutsch', fr:'Français', it:'Italiano', sv:'Svenska', es:'Español' };
const themeIds = Object.keys(themeNames);
const phaseNames = {
  idle:'Waiting', board:'Choose a clue', intro:'Question ready', open:'Chat is open',
  locked:'Answers locked', reveal:'Answer revealed', scoreboard:'Scoreboard',
};
const phaseInstructions = {
  idle:'Choose a game and start the show.', board:'Select an unused clue on the board above.',
  intro:'Open chat when you’re ready for answers.', open:'Viewers can answer in chat until the timer ends. You can lock it early.',
  locked:'Reveal the answer to show who got it right.', reveal:'Show scores or move on to the next question.',
  scoreboard:'Continue when you’re ready for the next question.',
};
const availableActions = {
  idle:['start'], board:['skip','stop'], intro:['open','skip','stop'],
  open:['lock','skip','stop'], locked:['reveal','skip','stop'],
  reveal:['scoreboard','next','skip','stop'], scoreboard:['next','skip','stop'],
};
const primaryActions = {
  idle:'start', intro:'open', open:'lock', locked:'reveal', reveal:'scoreboard', scoreboard:'next',
};
const actionButtons = [...document.querySelectorAll('[data-action]')];
const defaults = {
  format:'millionaire', language:'en', theme:'CLASSIC_TV_STUDIO', mode:'guided', difficulty:'progressive',
  seconds:20, show_timer:true, national:true, categories:['groceries','vehicles','electronics','collectibles','home'],
  pacing:{ intro:3, reveal:4, scoreboard:5 }, region:null,
};
const categoryNames = {
  groceries:'Groceries', vehicles:'Cars & vehicles', electronics:'Electronics',
  collectibles:'Trading cards & collectibles', home:'Home & other',
};
const demoContent = {
  en: {
    planet:'Which planet is known for its bright rings?', rare:'Name a country in Europe whose capital starts with B.',
    fill:'At a picnic, I might bring ___.', survey:'Name something you might take on a picnic.', emoji:'Name the saying',
    worlds:['Science','Places','Arts','Sports','History'], options:['Mars','Saturn','Mercury','Venus'],
  },
  pl: {
    planet:'Która planeta jest znana z jasnych pierścieni?', rare:'Podaj kraj w Europie, którego stolica zaczyna się na B.',
    fill:'Na piknik zabieram ___.', survey:'Wymień rzecz, którą można zabrać na piknik.', emoji:'Odgadnij powiedzenie',
    worlds:['Nauka','Miejsca','Sztuka','Sport','Historia'], options:['Mars','Saturn','Merkury','Wenus'],
  },
  de: {
    planet:'Welcher Planet ist für seine hellen Ringe bekannt?', rare:'Nenne ein europäisches Land, dessen Hauptstadt mit B beginnt.',
    fill:'Zum Picknick bringe ich ___ mit.', survey:'Nenne etwas, das man zum Picknick mitnehmen kann.', emoji:'Errate die Redewendung',
    worlds:['Wissenschaft','Orte','Kunst','Sport','Geschichte'], options:['Mars','Saturn','Merkur','Venus'],
  },
  fr: {
    planet:'Quelle planète est connue pour ses anneaux brillants ?', rare:'Nomme un pays d’Europe dont la capitale commence par B.',
    fill:'Pour un pique-nique, j’emporte ___.', survey:'Nomme un objet qu’on peut emporter en pique-nique.', emoji:'Devine l’expression',
    worlds:['Sciences','Lieux','Arts','Sports','Histoire'], options:['Mars','Saturne','Mercure','Vénus'],
  },
  it: {
    planet:'Quale pianeta è famoso per i suoi anelli luminosi?', rare:'Nomina un paese europeo la cui capitale inizia con B.',
    fill:'Per un picnic porterei ___.', survey:'Nomina qualcosa da portare a un picnic.', emoji:'Indovina il modo di dire',
    worlds:['Scienza','Luoghi','Arte','Sport','Storia'], options:['Marte','Saturno','Mercurio','Venere'],
  },
  sv: {
    planet:'Vilken planet är känd för sina ljusa ringar?', rare:'Nämn ett europeiskt land vars huvudstad börjar på B.',
    fill:'Till picknicken tar jag med ___.', survey:'Nämn något man kan ta med på picknick.', emoji:'Gissa uttrycket',
    worlds:['Vetenskap','Platser','Konst','Sport','Historia'], options:['Mars','Saturnus','Merkurius','Venus'],
  },
  es: {
    planet:'¿Qué planeta es conocido por sus anillos brillantes?', rare:'Nombra un país europeo cuya capital empiece por B.',
    fill:'Para un pícnic llevaría ___.', survey:'Nombra algo que podrías llevar a un pícnic.', emoji:'Adivina la expresión',
    worlds:['Ciencia','Lugares','Arte','Deportes','Historia'], options:['Marte','Saturno','Mercurio','Venus'],
  },
};
let catalog;
let state;
let status = 'connecting';
let dirty = false;
let busy = false;
let refreshing = false;
let saved = null;
let serverConfig = null;
let twitchTimer;
let practiceEligible = false;
let tipTimer;
let countdown;

function notice(message = '', error = false) {
  clearTimeout(tipTimer);
  const element = byId('notice');
  element.hidden = !message;
  text('notice', message);
  element.classList.toggle('error', error);
  if (message && !error) tipTimer = setTimeout(() => { element.hidden = true; }, 5000);
}

function selectOptions(element, entries) {
  const old = element.value;
  element.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));
  if (entries.some(([value]) => String(value) === old)) element.value = old;
}

function languageReference(format, language) {
  const references = catalog?.references ?? catalog?.tv_references;
  return catalog?.formats?.[format]?.references?.[language] ?? references?.[format]?.[language];
}

function defaultPriceRegion(language) {
  const settings = catalog?.languages?.[language];
  const regions = settings?.regions ?? {};
  const native = settings?.locale?.split('-').find(part => /^[A-Z]{2}$/.test(part));
  return regions[native] ? native : Object.keys(regions)[0];
}

function setRegions(language, preferred) {
  const format = byId('format').value;
  const forPrice = format === 'price';
  const select = byId('region');
  const requested = preferred === undefined ? select.value : preferred;
  const reference = languageReference(format, language);
  const regions = (forPrice ? catalog?.languages?.[language]?.regions : reference?.regions) ?? {};
  const entries = Object.entries(regions).filter(([key]) => /^[A-Z]{2}$/.test(key));
  const labelCountry = new Intl.DisplayNames(['en'], { type:'region' });
  const market = ([key, currency]) => [key, (labelCountry.of(key) ?? key) + (forPrice ? ' · ' + currency : '')];
  const auto = forPrice ? entries.find(([key]) => key === defaultPriceRegion(language)) : null;
  const items = [['', auto ? 'Automatic · ' + market(auto)[1] : 'Use language default'], ...entries.map(market)];
  if (forPrice && requested && /^[A-Z]{2}$/.test(requested) && !regions[requested]) {
    items.push([requested, (labelCountry.of(requested) ?? requested) + ' · No saved prices']);
  }
  selectOptions(select, items);
  select.value = items.some(([key]) => key === requested) ? requested : '';
  byId('region-label').hidden = items.length <= 1;
  text('region-title', forPrice ? 'Market and currency' : 'TV title region');
}

function prepareCatalog() {
  selectOptions(byId('format'), Object.entries(formats).map(([id, format]) => [id, format.name]));
  selectOptions(byId('language'), Object.entries(named));
  const seconds = catalog?.timers?.length ? catalog.timers : [10,15,20,30,45,60];
  selectOptions(byId('seconds'), seconds.map(value => [value, value + ' seconds']));
  byId('categories').replaceChildren(...Object.entries(categoryNames).map(([id, name]) => {
    const label = document.createElement('label');
    label.className = 'check';
    const input = document.createElement('input');
    input.type = 'checkbox'; input.name = 'categories'; input.value = id;
    const count = document.createElement('span');
    count.className = 'category-count';
    label.append(input, name, count);
    return label;
  }));
  byId('themes').replaceChildren(...themeIds.map(id => {
    const label = document.createElement('label');
    label.className = 'theme-card';
    const input = document.createElement('input');
    input.type = 'radio'; input.name = 'theme'; input.value = id;
    const swatch = document.createElement('span');
    swatch.className = 'swatch ' + id; swatch.setAttribute('aria-hidden', 'true');
    label.append(input, swatch, themeNames[id]);
    return label;
  }));
}

function writeConfig(config) {
  const next = { ...defaults, ...config };
  for (const name of ['format', 'language', 'mode', 'difficulty', 'seconds', 'theme']) field(name).value = next[name];
  field('national').checked = Boolean(next.national);
  field('show_timer').checked = next.show_timer !== false;
  for (const input of host.querySelectorAll('[name=categories]')) input.checked = next.categories.includes(input.value);
  for (const [name, value] of Object.entries({ ...defaults.pacing, ...next.pacing })) field(name).value = value;
  setRegions(next.language, next.region);
  saved = JSON.stringify(readConfig());
}

function readConfig() {
  return {
    format:field('format').value, language:field('language').value,
    theme:field('theme').value || defaults.theme, mode:field('mode').value, difficulty:field('difficulty').value,
    seconds:Number(field('seconds').value), show_timer:field('show_timer').checked, national:field('national').checked,
    categories:[...host.querySelectorAll('[name=categories]:checked')].map(input => input.value),
    pacing:{ intro:Number(field('intro').value), reveal:Number(field('reveal').value), scoreboard:Number(field('scoreboard').value) },
    region:byId('region').value || null,
  };
}

function showReference(config) {
  const reference = languageReference(config.format, config.language);
  const locale = catalog?.languages?.[config.language]?.locale;
  const defaultRegion = locale?.split('-').find(part => /^[A-Z]{2}$/.test(part));
  const item = reference?.regions?.[config.region || defaultRegion] ?? reference;
  const title = typeof item === 'string' ? item : item?.title;
  const row = byId('show-reference');
  row.hidden = !title;
  if (!title) return;
  let url;
  try { url = item.url ? new URL(item.url) : null; } catch { url = null; }
  if (url?.protocol === 'https:') {
    const link = document.createElement('a');
    link.className = 'reference-link';
    link.href = url.href; link.target = '_blank'; link.rel = 'noopener noreferrer';
    link.textContent = title;
    row.replaceChildren('TV format reference · ', link);
  } else row.textContent = 'TV format reference · ' + title;
}

function showTwitch() {
  const twitch = catalog?.twitch;
  const connected = twitch === true || ['connected','active','online','ready','running'].includes(twitch?.status ?? twitch?.state) ||
    twitch?.connected === true || twitch?.available === true;
  const channel = typeof twitch?.channel === 'string' ? twitch.channel : '';
  text('chat-status', connected ? 'Connected' : catalog ? 'Set up Twitch' : 'Checking');
  byId('chat-status').classList.toggle('live', connected);
  text('chat-caption', connected ? 'Trivioza reads answers from Twitch chat' + (channel ? ' in ' + channel : '') + '.' :
    'Connect Twitch in Mymio Live. You can test the show with a local guess while you set up.');
  byId('chat-link').hidden = connected || !catalog;
}

function priceSetup(config) {
  const region = config.region || defaultPriceRegion(config.language);
  const settings = catalog?.languages?.[config.language];
  const categories = settings?.price_categories?.[region] ?? {};
  const examples = settings?.price_examples?.[region] ?? {};
  const example = config.categories.map(category => examples[category]).find(product =>
    product?.brand && product.name && product.shop && product.currency && Number.isInteger(product.price) && product.price > 0);
  return { categories, example, region };
}

function sample(config) {
  const copy = demoContent[config.language] ?? demoContent.en;
  const question = { id:'demo', prompt:copy.planet };
  const example = {
    phase:'intro', round:1, config, question, preview:true,
    format_title:catalog?.formats?.[config.format]?.titles?.[config.language],
    ladder:{ step:4, safe:[5,10], prizes:[120,250,450,700,1100,1750,2800,4600,7300,11600,18500,29500,47000,75000,120000] },
  };
  if (config.format === 'millionaire') question.options = copy.options;
  else if (config.format === 'pointless') question.prompt = copy.rare;
  else if (config.format === 'price') {
    const offer = priceSetup(config).example;
    if (offer) {
      const { price, shop_url, ...product } = offer;
      example.practiceOffer = { price, shop_url };
      question.product = product;
    }
  }
  else if (config.format === 'jeopardy') {
    example.phase = 'board';
    example.board = copy.worlds.map(category => ({
      category, cells:[200,400,600,800,1000].map(points => ({ id:category+points, points, used:false })),
    }));
  } else if (config.format === 'america' || config.format === 'feud') {
    question.prompt = config.format === 'america' ? copy.fill : copy.survey;
    question.slots = ['B _ _ _ _ _','J _ _ _ _','S _ _ _ _ _ _ _','W _ _ _ _','F _ _ _ _','C _ _ _ _','N _ _ _ _ _'].map(mask => ({
      mask:config.format === 'america' ? mask : '••••••',
    }));
  } else if (config.format === 'emogenius') Object.assign(question, {prompt:copy.emoji, emoji:['🧊','👁️','🤝']});
  return example;
}

const preview = stage(byId('preview'), {
  showShopLink: true,
  choose(tile) { if (state?.phase === 'board') void run('choose', { tile }); },
});
const updateGuideWelcome = setupGuide(() => sample(readConfig()));

function update() {
  const phase = state?.phase ?? 'idle';
  const online = status === 'online' || status === 'connecting' && Boolean(state);
  const live = phase !== 'idle';
  updateGuideWelcome(!live && online && Boolean(catalog) && Boolean(state));
  const config = catalog ? readConfig() : defaults;
  const prices = config.format === 'price' ? priceSetup(config) : null;
  const priceReady = !prices || Boolean(prices.example);
  text('phase', phaseNames[phase] ?? 'Waiting');
  byId('phase').classList.toggle('live', live);
  text('preview-mode', live ? 'Live sync' : 'Style preview');
  byId('preview-mode').classList.toggle('live', live);
  text('preview-caption', live ? 'This is what viewers see in OBS.' :
    'Start a show when you’re ready. The OBS source stays transparent while the show is stopped.');
  text('next-instruction', !live && !priceReady && catalog ? 'Choose a product category with a saved shop price to start.' :
    state?.complete ? 'The show is complete. Stop it to select another game.' :
    live && state?.config?.mode === 'autopilot' ? 'Autopilot is running. You can skip a question or stop the show.' :
      phaseInstructions[phase] ?? phaseInstructions.idle);
  const next = primaryActions[phase];
  const activeActions = state?.complete ? ['stop'] : availableActions[phase] ?? [];
  for (const button of actionButtons) {
    const action = button.dataset.action;
    button.disabled = !online || !catalog || busy || !activeActions.includes(action) || action === 'start' && !priceReady;
    button.classList.toggle('primary', !button.disabled && action === next);
    button.hidden = action === 'start' ? live : action === 'stop' ? !live : false;
  }
  for (const input of host.querySelectorAll('select,input')) input.disabled = live || !catalog || busy;
  if (prices && catalog) {
    for (const input of host.querySelectorAll('[name=categories]')) {
      const count = prices.categories[input.value] ?? 0;
      input.disabled ||= count <= 0;
      input.parentElement.querySelector('.category-count').textContent = count ? String(count) : 'No prices';
    }
    text('price-coverage', !prices.region ? 'No saved shop prices for this language. Choose another language or check for new prices.' :
      priceReady ? '' : 'Select a category with saved shop prices or choose another market.');
  }
  byId('settings-save').disabled = !online || live || busy || !dirty;
  text('settings-state', !catalog ? 'Loading' : live ? 'Show running' : dirty ? 'Unsaved' : 'Saved');
  const isEligible = online && phase === 'open';
  byId('test-button').disabled = !isEligible || busy;
  if (isEligible !== practiceEligible) {
    text('test-status', isEligible ? 'Test before going live. This guess joins the current game and can score points.' : 'Start a question and open chat to try a guess.');
    practiceEligible = isEligible;
  }
  byId('price-options').hidden = config.format !== 'price';
  byId('refresh-prices').disabled = refreshing || live || !online;
  byId('pacing').hidden = config.mode !== 'autopilot';
  text('mode-help', config.mode === 'autopilot' ? 'Opens chat, reveals answers, shows scores and advances automatically.' :
    'Choose when to open chat, reveal answers and advance.');
  text('format-rules', formats[config.format]?.description ?? '');
  showReference(config);
  preview.render(live ? state : sample(config));
  if (phase === 'open' && !countdown) countdown = setInterval(() => preview.tick(), 140);
  if (phase !== 'open' && countdown) { clearInterval(countdown); countdown = null; }
}

async function saveConfig() {
  const config = readConfig();
  if (!config.categories.length) {
    if (config.format === 'price') throw new Error('Choose at least one product category for Price Check.');
    config.categories = defaults.categories;
  }
  const result = await control('configure', config);
  dirty = false;
  writeConfig(result?.state?.config ?? result?.config ?? config);
  connection.accept(result);
}

async function run(action, payload = {}) {
  if (busy) return;
  if ((action === 'start' || action === 'configure') && !host.reportValidity()) return;
  notice();
  busy = true;
  update();
  try {
    if (action === 'configure' || action === 'start' && dirty) await saveConfig();
    if (action !== 'configure') connection.accept(await control(action, payload));
    if (action === 'configure') notice('Show settings saved.');
  } catch (error) {
    notice(error instanceof Error ? error.message : 'Mymio could not complete that action.', true);
  } finally {
    busy = false;
    update();
  }
}

prepareCatalog();
writeConfig(defaults);
const connection = connect(next => {
  state = next;
  if (!dirty && next.config) {
    const signature = JSON.stringify(next.config);
    if (signature !== serverConfig) {
      writeConfig(next.config);
      serverConfig = signature;
    }
  }
  update();
}, next => {
  status = next;
  const online = next === 'online';
  text('connection', online ? 'Connected to Mymio' : next === 'reconnecting' ? 'Reconnecting to Mymio' : 'Mymio disconnected');
  const indicator = byId('connection').parentElement;
  indicator.classList.toggle('online', online);
  indicator.classList.toggle('offline', !online);
  update();
});

async function getCatalog(first = false) {
  try {
    const next = await readCatalog();
    const config = dirty ? readConfig() : state?.config ?? next.config;
    catalog = next;
    if (first) {
      prepareCatalog();
      writeConfig(config ?? defaults);
    } else if (config) {
      setRegions(config.language, config.region);
      if (dirty) dirty = saved !== JSON.stringify(readConfig());
    }
    obsUrl();
    showTwitch();
    update();
  } catch (error) {
    if (first) notice(error.message, true);
  }
}

void getCatalog(true);
twitchTimer = setInterval(() => { void getCatalog(!catalog); }, 15000);
update();

host.addEventListener('input', event => {
  if (event.target.name === 'language') setRegions(field('language').value, '');
  if (event.target.name === 'format') setRegions(field('language').value);
  dirty = saved !== JSON.stringify(readConfig());
  update();
});
host.addEventListener('submit', event => { event.preventDefault(); void run('configure'); });
for (const button of actionButtons) button.addEventListener('click', () => { void run(button.dataset.action); });

byId('practice-form').addEventListener('submit', async event => {
  event.preventDefault();
  if (busy || !practiceEligible) return;
  busy = true;
  update();
  try {
    const result = await simulate(byId('test-user').value.trim(), byId('test-answer').value.trim());
    connection.accept(result);
    text('test-status', result.accepted ? 'Test guess recorded.' : 'That guess was ignored. Check the answer format and use one guess per viewer per round.');
    if (result.accepted) byId('test-answer').value = '';
  } catch (error) { text('test-status', error.message); }
  finally { busy = false; update(); }
});

byId('refresh-prices').addEventListener('click', async () => {
  if (refreshing) return;
  refreshing = true; update();
  text('price-status', 'Checking public catalogs…');
  try {
    const result = await refreshPrices();
    const count = Object.values(result.saved ?? {}).reduce((total, amount) => total + (Number(amount) || 0), 0);
    const sourceNames = {
      'market:open-prices':'Open Prices', 'market:scryfall':'Scryfall',
      'market:pokemon-tcg':'Pokémon TCG API', 'exchange-rates':'Exchange rates',
    };
    const unavailable = (result.unavailable ?? []).map(id => sourceNames[id]).filter(Boolean);
    const summary = count ? count + ' reference entries saved.' : 'No new prices were saved.';
    text('price-status', summary + (unavailable.length ? ' Unavailable: ' + unavailable.join(', ') + '.' : ''));
    await getCatalog();
  } catch (error) { text('price-status', error.message); }
  finally { refreshing = false; update(); }
});

const obsPreferenceKey = 'trivioza.obs.preferences';
const obsOriginInput = byId('obs-origin');

function asObsOrigin(value) {
  try {
    const url = new URL(value);
    if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.search || url.hash ||
        !['/', '/trivioza', '/trivioza/'].includes(url.pathname)) return null;
    return url.origin;
  } catch { return null; }
}

function restoreObsPreferences() {
  try {
    const savedObs = JSON.parse(localStorage.getItem(obsPreferenceKey));
    const origin = asObsOrigin(savedObs?.origin);
    if (origin) obsOriginInput.value = origin;
    if (['1280x720', '1920x1080'].includes(savedObs?.resolution)) byId('resolution').value = savedObs.resolution;
    byId('sound').checked = savedObs?.sound === true;
  } catch { /* The source can still be configured without browser storage. */ }
}

function obsUrl() {
  const defaultOrigin = asObsOrigin(catalog?.obs_origin) ?? location.origin;
  const custom = obsOriginInput.value.trim();
  const origin = custom ? asObsOrigin(custom) : defaultOrigin;
  obsOriginInput.placeholder = defaultOrigin;
  obsOriginInput.setAttribute('aria-invalid', String(!origin));
  byId('obs-host-error').hidden = Boolean(origin);
  byId('copy').disabled = !origin;
  if (!origin) {
    byId('obs-url').value = '';
    byId('open-obs').removeAttribute('href');
    return null;
  }
  const url = new URL('/trivioza/', origin);
  const resolution = byId('resolution').value;
  const sound = byId('sound').checked;
  const [width, height] = resolution.split('x');
  url.searchParams.set('size', resolution);
  if (sound) url.searchParams.set('sound', '1');
  byId('obs-url').value = url.href;
  byId('open-obs').href = url.href;
  text('obs-instruction', 'Add a Browser Source in OBS. Paste the URL and set the width and height to ' + width + ' × ' + height + '.' +
    (sound ? ' If sound stays muted, click the source once using Interact.' : ''));
  try { localStorage.setItem(obsPreferenceKey, JSON.stringify({ origin:custom ? origin : '', resolution, sound })); }
  catch { /* The selected URL remains available when storage is disabled. */ }
  return url.href;
}

for (const id of ['resolution','sound']) byId(id).addEventListener('change', obsUrl);
obsOriginInput.addEventListener('input', obsUrl);
restoreObsPreferences();
obsUrl();
byId('copy').addEventListener('click', async () => {
  const url = obsUrl();
  if (!url) return;
  try {
    await navigator.clipboard.writeText(url);
    notice('OBS URL copied.');
  } catch {
    byId('obs-url').select();
    notice('The URL is selected. Press Ctrl+C or Command+C to copy it.');
  }
});
byId('test-sound').addEventListener('click', async () => {
  if (!await playSound('intro')) notice('Sound is unavailable in this browser tab.', true);
});
window.addEventListener('pagehide', event => {
  if (event.persisted) return;
  clearTimeout(tipTimer); clearInterval(twitchTimer); clearInterval(countdown);
  connection.stop();
});
