const SVG = 'http://www.w3.org/2000/svg';
const art = {
  groceries: [
    ['path', { d:'M35 58h78l-8 52H42Z', fill:'#d79558', stroke:'#f6c584' }],
    ['path', { d:'M42 60c4-31 20-41 28-16v20', fill:'#e6a55a', stroke:'#f1cf8a' }],
    ['path', { d:'M65 71c-5-25 10-31 15-17 4-18 25-11 24 5l-6 17', fill:'#90b579', stroke:'#c7df96' }],
    ['path', { d:'M35 72h78l-7 36H43Z', fill:'#bc753f', stroke:'#f6c584' }],
    ['path', { d:'M55 76v28m19-28v28m19-28v28', stroke:'#f0ae78' }],
  ],
  vehicles: [
    ['path', { d:'M30 82l11-18h13l13-22h35l15 23h5q8 3 9 14l-1 17H20l1-8q3-5 9-6Z', fill:'#b2c9e2', stroke:'#e7effa' }],
    ['path', { d:'M57 65l13-18h29l11 18Z', fill:'#3d557a', stroke:'#edf6ff' }],
    ['path', { d:'M86 48v17', stroke:'#e7effa' }],
    ['path', { d:'M24 87h10m85-11h9', stroke:'#f7c773' }],
    ['circle', { cx:'46', cy:'95', r:'10', fill:'#303d56', stroke:'#bdcde2' }],
    ['circle', { cx:'109', cy:'95', r:'10', fill:'#303d56', stroke:'#bdcde2' }],
  ],
  electronics: [
    ['rect', { x:'29', y:'32', width:'90', height:'65', rx:'6', fill:'#373f66', stroke:'#c3cafa' }],
    ['rect', { x:'36', y:'39', width:'76', height:'51', rx:'3', fill:'#7d89c8', stroke:'#aebaf5' }],
    ['path', { d:'M43 82L62 59l16 12 20-23h10', stroke:'#e8e8ff', 'stroke-width':'4' }],
    ['path', { d:'M69 103v8m12-8v8m-22 1h33', stroke:'#c3cafa' }],
  ],
  collectibles: [
    ['rect', { x:'38', y:'39', width:'50', height:'71', rx:'6', transform:'rotate(-15 63 74)', fill:'#4f568f', stroke:'#c1cbfb' }],
    ['rect', { x:'54', y:'35', width:'49', height:'72', rx:'6', transform:'rotate(13 78 71)', fill:'#b28ec6', stroke:'#ead5f6' }],
    ['path', { d:'M78 50l4 13 13 5-13 5-5 14-4-14-14-5 14-5Z', fill:'#fff2bd', stroke:'#fff0a0' }],
    ['path', { d:'M68 94h20', stroke:'#ead5f6' }],
  ],
  home: [
    ['path', { d:'M45 31h58l10 45H35Z', fill:'#f4c489', stroke:'#ffdeaa' }],
    ['path', { d:'M52 42h44l6 23H46Z', fill:'#ffdea0', stroke:'#ffe6c5' }],
    ['path', { d:'M74 76v27m-19 5h37', stroke:'#c2aaa5', 'stroke-width':'6' }],
    ['path', { d:'M42 80h64', stroke:'#fab69e' }],
  ],
};

function illustration(product) {
  const image = document.createElementNS(SVG, 'svg');
  image.setAttribute('viewBox', '0 0 148 140');
  image.setAttribute('role', 'img');
  image.setAttribute('aria-label', product.name || 'Product category illustration');
  const back = document.createElementNS(SVG, 'circle');
  for (const [name, value] of Object.entries({ cx:'74', cy:'69', r:'55', fill:'currentColor', opacity:'.07' })) back.setAttribute(name, value);
  image.append(back);
  for (const [element, attributes] of art[product.category] ?? art.home) {
    const shape = document.createElementNS(SVG, element);
    shape.setAttribute('stroke-linecap', 'round');
    shape.setAttribute('stroke-linejoin', 'round');
    shape.setAttribute('stroke-width', '2.5');
    shape.setAttribute('fill', 'none');
    for (const [name, value] of Object.entries(attributes)) shape.setAttribute(name, value);
    image.append(shape);
  }
  if (product.emoji) {
    const seal = document.createElementNS(SVG, 'circle');
    for (const [name, value] of Object.entries({ cx:'113', cy:'105', r:'20', fill:'#151a28', stroke:'#ffffff', 'stroke-opacity':'.45' })) seal.setAttribute(name, value);
    const pictogram = document.createElementNS(SVG, 'text');
    for (const [name, value] of Object.entries({ x:'113', y:'113', 'font-size':'23', fill:'#ffffff', 'text-anchor':'middle', 'font-family':'Segoe UI Emoji, Apple Color Emoji, Noto Color Emoji, sans-serif' })) pictogram.setAttribute(name, value);
    pictogram.textContent = [...String(product.emoji)].slice(0, 8).join('');
    image.append(seal, pictogram);
  }
  return image;
}

export function drawProduct(product) {
  const fallback = illustration(product);
  if (!product.image) return fallback;
  let source;
  try { source = new URL(product.image, new URL('/live/trivioza/', location.href)); } catch { return fallback; }
  if (source.origin !== location.origin || !source.pathname.startsWith('/live/trivioza/assets/')) return fallback;
  const image = document.createElement('img');
  image.src = source.href;
  image.alt = product.name;
  image.addEventListener('error', () => image.replaceWith(fallback), { once:true });
  return image;
}
