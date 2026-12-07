const examples = {
  en: {
    viewer: 'Practice viewer', planet: 'Saturn', countries: ['Serbia', 'Slovakia', 'Germany'],
    picnic: ['Blanket', 'Juice', 'Sandwich', 'Water', 'Fruit', 'Cheese', 'Napkins'],
    saying: 'Break the ice', hint: 'A saying',
  },
  pl: {
    viewer: 'Widz testowy', planet: 'Saturn', countries: ['Serbia', 'Słowacja', 'Niemcy'],
    picnic: ['Koc', 'Sok', 'Kanapkę', 'Wodę', 'Owoce', 'Ser', 'Serwetki'],
    saying: 'Przełamać lody', hint: 'Powiedzenie',
  },
  de: {
    viewer: 'Testzuschauer', planet: 'Saturn', countries: ['Serbien', 'Slowakei', 'Deutschland'],
    picnic: ['Decke', 'Saft', 'Sandwich', 'Wasser', 'Obst', 'Käse', 'Servietten'],
    saying: 'Das Eis brechen', hint: 'Eine Redewendung',
  },
  fr: {
    viewer: 'Spectateur test', planet: 'Saturne', countries: ['Serbie', 'Slovaquie', 'Allemagne'],
    picnic: ['Couverture', 'Jus', 'Sandwich', 'Eau', 'Fruits', 'Fromage', 'Serviettes'],
    saying: 'Briser la glace', hint: 'Une expression',
  },
  it: {
    viewer: 'Spettatore di prova', planet: 'Saturno', countries: ['Serbia', 'Slovacchia', 'Germania'],
    picnic: ['Coperta', 'Succo', 'Panino', 'Acqua', 'Frutta', 'Formaggio', 'Tovaglioli'],
    saying: 'Rompere il ghiaccio', hint: 'Un modo di dire',
  },
  sv: {
    viewer: 'Testtittare', planet: 'Saturnus', countries: ['Serbien', 'Slovakien', 'Tyskland'],
    picnic: ['Filt', 'Juice', 'Smörgås', 'Vatten', 'Frukt', 'Ost', 'Servetter'],
    saying: 'Bryta isen', hint: 'Ett uttryck',
  },
  es: {
    viewer: 'Espectador de prueba', planet: 'Saturno', countries: ['Serbia', 'Eslovaquia', 'Alemania'],
    picnic: ['Manta', 'Zumo', 'Bocadillo', 'Agua', 'Fruta', 'Queso', 'Servilletas'],
    saying: 'Romper el hielo', hint: 'Una expresión',
  },
};

const surveyPoints = [32, 22, 16, 12, 8, 6, 4];
const mask = value => [...value].map((letter, index) => index === 0 ? letter : '_').join(' ');

// The practice snapshots run only in the browser. They never submit a guess or change the live match.
export function rehearsal(example) {
  const { practiceOffer, ...preview } = example;
  const config = { ...preview.config };
  const { format, language } = config;
  const copy = examples[language] ?? examples.en;
  const question = { ...example.question };
  const ladder = { ...example.ladder, step: 1 };
  const column = example.board?.[0];
  const tile = column?.cells[0];
  let correct = question.options?.[1] ?? copy.planet;
  let answer = correct;
  let points = 120;
  let accepted = [];

  switch (format) {
    case 'millionaire':
      answer = 'B';
      points = ladder.prizes?.[0] ?? points;
      break;
    case 'pointless':
      accepted = copy.countries.map((text, index) => ({ text, points: [0, 12, 52][index] }));
      correct = answer = accepted[0].text;
      points = 800;
      break;
    case 'price': {
      const currency = question.product?.currency;
      correct = currency && Number.isInteger(practiceOffer?.price) ? practiceOffer.price / 100 : null;
      answer = correct === null ? '' : new Intl.NumberFormat(language, { style: 'currency', currency }).format(correct);
      points = 1500;
      break;
    }
    case 'jeopardy':
      question.category = column?.category;
      question.points = tile?.points ?? 200;
      points = question.points;
      break;
    case 'america':
    case 'feud':
      accepted = copy.picnic.map((text, index) => ({ text, points: format === 'feud' ? surveyPoints[index] : 100 }));
      correct = answer = accepted[0].text;
      points = accepted[0].points;
      break;
    case 'emogenius':
      question.emoji = ['🔨', '🧊'];
      correct = answer = copy.saying;
      points = 300;
      break;
  }

  function state(phase, answered = false, deadlineMs = null) {
    const reveal = phase === 'reveal' || phase === 'scoreboard';
    const publicQuestion = { ...question };
    if (reveal) {
      publicQuestion.answer = correct;
      publicQuestion.answers = accepted;
      if (question.product && practiceOffer?.shop_url) publicQuestion.product = { ...question.product, shop_url: practiceOffer.shop_url };
    }
    if (format === 'america' || format === 'feud') {
      publicQuestion.slots = accepted.map(({ text, points: slotPoints }, index) => ({
        mask: format === 'america' ? mask(text) : '',
        ...(reveal || (answered && index === 0) ? { answer: text, points: slotPoints } : {}),
      }));
    }
    if (format === 'emogenius' && (answered || reveal)) publicQuestion.hint = copy.hint;
    const scores = answered && reveal && answer ? [{ name: copy.viewer, points, detail: answer === 'B' ? correct : answer }] : [];
    return {
      ...preview,
      config,
      ladder,
      phase,
      preview: true,
      question: publicQuestion,
      answered: Number(answered),
      poll: format === 'millionaire' && answered ? [0, 100, 0, 0] : [],
      deadline_ms: phase === 'open' ? deadlineMs : null,
      winners: phase === 'reveal' ? scores : [],
      leaderboard: phase === 'scoreboard' ? scores : [],
    };
  }

  return { state, answer };
}
