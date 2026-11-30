/* A história econômica do Real — linha do tempo horizontal.
   Lê window.TIMELINE (timeline.js) e renderiza tudo dinamicamente.
   Sem frameworks, sem build. Todo texto entra no DOM via textContent. */
(function () {
  'use strict';

  var T = window.TIMELINE;
  var doc = document.documentElement;
  var scroller = document.getElementById('scroller');
  var stage = document.getElementById('stage');
  var bgsEl = document.getElementById('bgs');
  var track = document.getElementById('track');
  var creditsEl = document.getElementById('credits');
  var ropePattern = document.getElementById('rope-pattern');
  var rulerEl = document.getElementById('ruler');
  var hudYear = document.getElementById('hud-year');
  var hudCount = document.getElementById('hud-count');
  var hudTotal = document.getElementById('hud-total');

  if (!T || !Array.isArray(T.governments)) {
    var msg = document.createElement('p');
    msg.className = 'noscript';
    msg.textContent = 'Não foi possível carregar os dados (timeline.js).';
    document.body.appendChild(msg);
    return;
  }

  var meta = T.meta || {};
  var mqReduce = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var reduce = !!mqReduce.matches;
  doc.classList.toggle('reduce', reduce);

  /* ---------- utilitários de DOM ---------- */
  function add(el, c) {
    if (c === null || c === undefined || c === false) return;
    if (Array.isArray(c)) { for (var i = 0; i < c.length; i++) add(el, c[i]); return; }
    el.appendChild(c.nodeType ? c : document.createTextNode(String(c)));
  }
  function h(tag, props) {
    var el = document.createElement(tag);
    if (props) {
      for (var k in props) {
        if (!Object.prototype.hasOwnProperty.call(props, k)) continue;
        var v = props[k];
        if (v === null || v === undefined || v === false) continue;
        if (k === 'class') el.className = v;
        else el.setAttribute(k, v === true ? '' : v);
      }
    }
    for (var i = 2; i < arguments.length; i++) add(el, arguments[i]);
    return el;
  }
  function safeUrl(u) { return typeof u === 'string' && /^https?:\/\//i.test(u) ? u : null; }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function str(v) { return v === null || v === undefined ? '' : String(v); }
  function arr(v) { return Array.isArray(v) ? v : []; }
  function offsetIn(el, root) {
    var x = 0;
    while (el && el !== root) { x += el.offsetLeft; el = el.offsetParent; }
    return x;
  }

  /* ---------- fontes ---------- */
  var srcMap = {};
  if (Array.isArray(T.sources)) {
    T.sources.forEach(function (s) { if (s && s.id) srcMap[s.id] = s; });
  } else if (T.sources && typeof T.sources === 'object') {
    Object.keys(T.sources).forEach(function (k) { srcMap[k] = T.sources[k]; });
  }
  var typeLabel = {};
  arr(T.eventTypes).forEach(function (t) { if (t && t.id) typeLabel[t.id] = t.label; });

  function sourcesBlock(ids, label) {
    ids = arr(ids).filter(Boolean);
    if (!ids.length) return null;
    var ul = h('ul', { 'class': 'src-list' });
    ids.forEach(function (id) {
      var s = srcMap[id];
      var li = h('li');
      if (!s) {
        li.appendChild(h('span', { 'class': 'src-id' }, id));
        li.appendChild(document.createTextNode(' (fonte não localizada)'));
        ul.appendChild(li);
        return;
      }
      var kindTxt = (T.sourceKinds && T.sourceKinds[s.kind]) || '';
      li.appendChild(h('span', { 'class': 'src-id', title: kindTxt }, id + (s.kind ? ' · ' + s.kind : '')));
      li.appendChild(document.createTextNode(' ' + str(s.title)));
      arr(s.links).forEach(function (l) {
        var u = safeUrl(l && l.url);
        if (!u) return;
        li.appendChild(h('a', { 'class': 'src-link', href: u, target: '_blank', rel: 'noopener noreferrer' }, str(l.title) || u));
      });
      if (s.note) li.appendChild(h('span', { 'class': 'src-note' }, str(s.note)));
      ul.appendChild(li);
    });
    return h('details', { 'class': 'src' }, h('summary', null, (label || 'Fontes') + ' (' + ids.length + ')'), ul);
  }

  /* ---------- selos ---------- */
  var STAMP = {
    'fato': 'Fato',
    'interpretacao': 'Interpretação',
    'choque-externo': 'Choque externo',
    'nao-confirmado': 'Não confirmado'
  };
  function stamp(kind) {
    return h('span', { 'class': 'stamp st-' + kind }, STAMP[kind] || str(kind));
  }

  /* ---------- "ler mais" ---------- */
  var clamps = [];
  function wireClamp(card) {
    var body = card.querySelector('.cl-body');
    var btn = card.querySelector('.more');
    if (!body || !btn) return;
    var entry = { card: card, body: body, btn: btn };
    btn.addEventListener('click', function () {
      var open = card.classList.toggle('open');
      btn.textContent = open ? 'ler menos ▴' : 'ler mais ▾';
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (!open) body.scrollTop = 0;
    });
    clamps.push(entry);
  }
  function refreshClamps() {
    var need = clamps.map(function (c) {
      return c.card.classList.contains('open') || c.body.scrollHeight > c.body.clientHeight + 3;
    });
    clamps.forEach(function (c, i) {
      c.btn.hidden = !need[i];
      c.card.classList.toggle('has-more', need[i] && !c.card.classList.contains('open'));
    });
  }
  function moreBtn() { return h('button', { type: 'button', 'class': 'more', hidden: true, 'aria-expanded': 'false' }, 'ler mais ▾'); }

  /* ---------- blocos reutilizáveis ---------- */
  function listOf(items, cls) {
    items = arr(items);
    if (!items.length) return null;
    return h('ul', { 'class': cls || 'plain' }, items.map(function (t) {
      return h('li', null, typeof t === 'string' ? t : str(t && (t.text || t.title)));
    }));
  }
  function balloon(it, tone) {
    var who = it && it.who ? h('b', { 'class': 'bl-who' }, str(it.who)) : null;
    var text = typeof it === 'string' ? it : str(it && it.text);
    return h('div', { 'class': 'balloon ' + (tone || '') }, who, h('p', null, text), sourcesBlock(it && it.sources));
  }

  /* ---------- registro de itens do trilho ---------- */
  var chunks = [];       // {el, left, w, vis, kind, gi}
  var evs = [];          // {id, el, rise, stem, dot, chunk, rel, abs, w, q, year}
  var stopEls = [];      // {el, chunk, kind}
  var govChunks = [];    // chunks de governo na ordem
  var totalEvents = 0;

  function addChunk(el, kind, gi) {
    var c = { el: el, left: 0, w: 0, vis: true, kind: kind, gi: gi };
    chunks.push(c);
    return c;
  }
  function markStop(el, chunk, kind) { stopEls.push({ el: el, chunk: chunk, kind: kind }); }

  /* ---------- CAPA ---------- */
  function buildCover() {
    var words = str(meta.title || 'A história econômica do Real').split(' ');
    var last = words.pop();
    var rest = words.join(' ');

    var legend = h('div', { 'class': 'legend' });
    var rule = str(meta.ruleOfGold);
    var sentences = (rule.match(/[^.!?]+[.!?]+/g) || []).map(function (s) { return s.trim(); });
    function sentenceFor(label, alt) {
      var found = '';
      sentences.forEach(function (s) {
        var n = s.toLowerCase();
        if (n.indexOf(label) === 0 || (alt && n.indexOf(alt) === 0)) found = s;
      });
      return found;
    }
    [
      ['fato', 'fato', ''],
      ['interpretacao', 'interpretação', 'interpretacao'],
      ['choque-externo', 'choque externo', ''],
      ['nao-confirmado', 'sem fonte', '']
    ].forEach(function (d) {
      var s = sentenceFor(d[1], d[2]);
      var explain = s ? s.replace(/^[^=]*=\s*/, '') : '';
      if (d[0] === 'nao-confirmado' && s) explain = s;
      legend.appendChild(h('div', { 'class': 'legend-item' }, stamp(d[0]), explain ? h('span', null, explain) : null));
    });

    var el = h('section', { 'class': 'chunk cover', 'aria-label': 'Capa' },
      h('div', { 'class': 'cover-in' },
        h('p', { 'class': 'cover-kicker' }, 'Pesquisa de ' + str(meta.researchDateLabel) + ' · ' + totalEventsCount() + ' acontecimentos · ' + T.governments.length + ' governos'),
        h('h1', { 'class': 'logo', 'aria-label': str(meta.title) },
          h('span', { 'class': 'logo-small' }, rest),
          h('span', { 'class': 'logo-big' }, last.toUpperCase())),
        h('p', { 'class': 'cover-desc' }, str(meta.description)),
        legend,
        h('p', { 'class': 'scroll-hint' }, 'role para começar ', h('span', { 'class': 'arrow', 'aria-hidden': 'true' }, '→'))
      )
    );
    return el;
  }
  function totalEventsCount() {
    var n = 0;
    T.governments.forEach(function (g) { n += arr(g.events).length; });
    return n;
  }

  /* ---------- GOVERNO: manchete ---------- */
  function govYears(g) {
    var p = g.period || {};
    var a = str(p.start).slice(0, 4), b = str(p.end).slice(0, 4);
    return a && b ? (a === b ? a : a + '–' + b) : '';
  }
  function buildHeadline(g, gi) {
    var p = g.period || {};
    var team = arr(g.team);
    var teamBlock = null;
    if (team.length || arr(g.teamNotes).length) {
      teamBlock = h('div', { 'class': 'expediente' },
        h('h4', null, 'Expediente'),
        h('ul', { 'class': 'plain' }, team.map(function (m) {
          return h('li', null,
            h('b', null, str(m.role) + ': '), str(m.who),
            m.period ? h('span', { 'class': 'muted' }, ' (' + str(m.period) + ')') : null,
            m.unconfirmed ? [' ', stamp('nao-confirmado')] : null,
            m.unconfirmed && m.unconfirmedNote ? h('span', { 'class': 'note' }, ' ' + str(m.unconfirmedNote)) : null);
        })),
        listOf(g.teamNotes, 'plain notes'),
        sourcesBlock(g.teamSources, 'Fontes do expediente'));
    }
    var card = h('article', { 'class': 'panel card headline' },
      h('div', { 'class': 'cl-body' },
        h('p', { 'class': 'edition' }, 'Governo ' + (gi + 1) + ' de ' + T.governments.length + (g.status === 'em-curso' ? ' · em curso' : '')),
        h('h2', { 'class': 'manchete' }, str(g.title || g.name)),
        h('p', { 'class': 'subtitle' }, str(g.subtitle)),
        h('p', { 'class': 'period-band' }, str(p.label)),
        p.note ? h('p', { 'class': 'period-note' }, str(p.note)) : null,
        teamBlock),
      moreBtn());
    wireClamp(card);
    return card;
  }

  /* ---------- GOVERNO: números ---------- */
  function numberCard(it) {
    var isDollar = it.id === 'dolar';
    var card = h('article', { 'class': 'ncard card' + (isDollar ? ' price-tag' : '') + (it.unconfirmed ? ' is-unconf' : '') },
      h('div', { 'class': 'cl-body' },
        h('h3', { 'class': 'n-label' }, str(it.label || it.shortLabel)),
        it.shortLabel && it.label && it.shortLabel !== it.label ? h('p', { 'class': 'n-short' }, str(it.shortLabel)) : null,
        h('p', { 'class': 'n-head' }, str(it.headline)),
        listOf(it.lines, 'n-lines'),
        it.unconfirmed ? h('p', { 'class': 'unconf-box' }, stamp('nao-confirmado'), ' ', str(it.unconfirmedNote)) :
          (it.unconfirmedNote ? h('p', { 'class': 'note' }, 'Ressalva: ' + str(it.unconfirmedNote)) : null)),
      moreBtn(),
      h('div', { 'class': 'card-foot' }, sourcesBlock(it.sources)));
    wireClamp(card);
    return card;
  }
  function tableBlock(t) {
    var cols = arr(t.columns), rows = arr(t.rows);
    var table = h('table', { 'class': 'dtable' },
      cols.length ? h('thead', null, h('tr', null, cols.map(function (c) { return h('th', null, str(c)); }))) : null,
      h('tbody', null, rows.map(function (r) { return h('tr', null, arr(r).map(function (c) { return h('td', null, str(c)); })); })));
    return h('details', { 'class': 'tbl' },
      h('summary', null, str(t.title || 'Tabela')),
      h('div', { 'class': 'tbl-wrap' }, table),
      listOf(t.notes, 'plain notes'),
      sourcesBlock(t.sources));
  }
  function buildNumbers(g) {
    var nums = g.numbers || {};
    var items = arr(nums.items);
    var grid = h('div', { 'class': 'ngrid' }, items.map(numberCard));

    var others = arr(nums.otherNumbers), tables = arr(nums.detailTables);
    if (others.length || tables.length) {
      var extra = h('article', { 'class': 'ncard card extra' },
        h('div', { 'class': 'cl-body' },
          h('h3', { 'class': 'n-label' }, 'Mais números'),
          others.length ? h('ul', { 'class': 'n-lines' }, others.map(function (o) {
            return h('li', null, str(o.text), o.sources ? sourcesBlock(o.sources) : null);
          })) : null,
          tables.map(tableBlock)),
        moreBtn());
      wireClamp(extra);
      grid.appendChild(extra);
    }
    var notes = [];
    if (nums.valuesNote) notes.push(h('p', null, h('b', null, 'Valores: '), str(nums.valuesNote)));
    if (nums.seriesWarning) notes.push(h('p', null, h('b', null, 'Atenção às séries: '), str(nums.seriesWarning)));
    var strip = h('div', { 'class': 'strip card' },
      h('div', { 'class': 'cl-body' }, notes),
      moreBtn());
    wireClamp(strip);
    return h('div', { 'class': 'panel numbers' }, strip, grid);
  }

  /* ---------- EVENTOS ---------- */
  function buildEvent(e, g, gi) {
    var milestone = !!e.milestone;
    var stamps = h('div', { 'class': 'stamps' });
    arr(e.badges).forEach(function (b) { stamps.appendChild(stamp(b)); });
    if (e.unconfirmed) stamps.appendChild(stamp('nao-confirmado'));

    var facts = arr(e.facts), interps = arr(e.interpretations);
    var body = h('div', { 'class': 'cl-body' },
      h('h3', { 'class': 'ev-title' }, str(e.title)),
      e.what ? h('p', { 'class': 'ev-what' }, str(e.what)) : null,
      e.who ? h('p', { 'class': 'kv' }, h('b', null, 'Quem decidiu: '), str(e.who)) : null,
      e.effect ? h('p', { 'class': 'kv effect' }, h('b', null, 'Efeito medido: '), str(e.effect)) : null,
      facts.length ? h('div', { 'class': 'facts' }, h('h4', null, 'Fatos'), listOf(facts, 'plain')) : null,
      interps.length ? h('div', { 'class': 'interps' }, h('h4', null, 'Interpretações'),
        interps.map(function (it) { return balloon(it, 'b-int'); })) : null,
      e.unconfirmedNote ? h('p', { 'class': e.unconfirmed ? 'unconf-box' : 'note' },
        e.unconfirmed ? [stamp('nao-confirmado'), ' '] : 'Ressalva: ', str(e.unconfirmedNote)) : null);

    var card = h('article', { 'class': 'card ev-card' + (milestone ? ' milestone' : '') + (e.unconfirmed ? ' is-unconf' : '') },
      h('header', { 'class': 'ev-head' },
        milestone ? h('span', { 'class': 'burst' }, 'Marco') : null,
        h('time', { 'class': 'ev-date', datetime: str(e.date) }, str(e.dateLabel || e.date)),
        stamps),
      body,
      moreBtn(),
      h('div', { 'class': 'card-foot' }, sourcesBlock(e.sources)));
    wireClamp(card);

    var rise = h('div', { 'class': 'ev-rise' }, card);
    var stem = h('div', { 'class': 'ev-stem', 'aria-hidden': 'true' });
    var dot = h('div', { 'class': 'ev-dot', 'aria-hidden': 'true' });
    var below = h('div', { 'class': 'ev-below' }, arr(e.types).map(function (t) {
      return h('span', { 'class': 'chip' }, typeLabel[t] || t);
    }));
    var wrap = h('div', { 'class': 'ev' + (milestone ? ' milestone' : ''), 'data-ev': str(e.id), 'data-gov': gi }, stem, dot, rise, below);
    return { el: wrap, rise: rise, stem: stem, dot: dot, data: e };
  }

  function sortedEvents(g) {
    return arr(g.events).map(function (e, i) { return { e: e, i: i }; })
      .sort(function (a, b) {
        var ka = str(a.e.sortKey || a.e.date), kb = str(b.e.sortKey || b.e.date);
        if (ka < kb) return -1;
        if (ka > kb) return 1;
        return a.i - b.i;
      }).map(function (x) { return x.e; });
  }

  /* ---------- DEBATE ---------- */
  function buildDebate(g) {
    var d = g.debate;
    if (!d) return null;
    var frag = h('div', { 'class': 'debate' });

    var head = h('article', { 'class': 'panel card debate-head' },
      h('div', { 'class': 'cl-body' },
        h('p', { 'class': 'kicker' }, 'O debate'),
        h('h3', { 'class': 'h-slab' }, str(d.title)),
        d.intro ? h('p', null, str(d.intro)) : null,
        d.factsLead ? h('div', { 'class': 'facts-lead' }, h('h4', null, 'Fatos que todos aceitam'), h('p', null, str(d.factsLead))) : null),
      moreBtn(),
      h('div', { 'class': 'card-foot' }, sourcesBlock(d.factsSources)));
    wireClamp(head);
    frag.appendChild(head);

    var sides = Array.isArray(d.sides) ? d.sides : [d.inFavor, d.against].filter(Boolean);
    var duo = h('div', { 'class': 'duo' + (sides.length > 2 ? ' multi' : '') });
    sides.forEach(function (s, i) {
      if (i > 0) duo.appendChild(h('span', { 'class': 'vs', 'aria-hidden': 'true' }, '×'));
      var tone = 'tone-' + (i % 4);
      var sc = h('article', { 'class': 'card side ' + tone },
        h('div', { 'class': 'cl-body' },
          h('h4', { 'class': 'side-label' }, str(s.label)),
          arr(s.items).map(function (it) { return balloon(it, 'b-side'); })),
        moreBtn());
      wireClamp(sc);
      duo.appendChild(sc);
    });
    var duoPanel = h('div', { 'class': 'panel duo-panel' }, duo);
    frag.appendChild(duoPanel);

    var others = arr(d.otherNotes);
    if (d.conclusion || others.length) {
      var end = h('article', { 'class': 'panel card debate-end' },
        h('div', { 'class': 'cl-body' },
          d.conclusion ? h('div', { 'class': 'conclusion' }, h('h4', null, 'O que dá para concluir'), h('p', null, str(d.conclusion))) : null,
          others.map(function (o) {
            return h('div', { 'class': 'onote' },
              h('h4', null, str(o.title), ' ', o.badge ? stamp(o.badge) : null),
              o.who ? h('p', { 'class': 'muted' }, str(o.who)) : null,
              h('p', null, str(o.text)),
              sourcesBlock(o.sources));
          })),
        moreBtn());
      wireClamp(end);
      frag.appendChild(end);
    }
    return { el: frag, head: head, duo: duoPanel, end: frag.querySelector('.debate-end') };
  }

  /* ---------- FIM DO GOVERNO ---------- */
  function buildSummary(g) {
    var out = [];
    var items = arr(g.summary).slice(0, 5);
    var sum = h('article', { 'class': 'panel card summary' },
      h('div', { 'class': 'cl-body' },
        h('p', { 'class': 'kicker' }, 'Fim do governo'),
        h('h3', { 'class': 'h-slab' }, str(g.summaryTitle || 'Resumo')),
        h('ol', { 'class': 'sum-list' }, items.map(function (t) { return h('li', null, str(t)); }))),
      moreBtn());
    wireClamp(sum);
    out.push(sum);

    var ext = arr(g.externalContext);
    if (ext.length) {
      var ec = h('article', { 'class': 'panel card external' },
        h('div', { 'class': 'cl-body' },
          h('p', { 'class': 'kicker' }, stamp('choque-externo')),
          h('h3', { 'class': 'h-slab' }, 'Contexto externo'),
          listOf(ext, 'plain')),
        moreBtn(),
        h('div', { 'class': 'card-foot' }, sourcesBlock(g.externalContextSources)));
      wireClamp(ec);
      out.push(ec);
    }

    var seq = arr(g.sequenceNotes), unc = arr(g.unconfirmed);
    if (seq.length || unc.length) {
      var more = h('article', { 'class': 'panel card seqnotes' },
        h('div', { 'class': 'cl-body' },
          seq.length ? h('div', null, h('h4', null, 'Na sequência'),
            h('ul', { 'class': 'plain' }, seq.map(function (n) {
              return h('li', null, h('b', null, str(n.dateLabel) + ': '), str(n.text), sourcesBlock(n.sources));
            }))) : null,
          unc.length ? h('div', null, h('h4', null, 'Ainda não confirmado ', stamp('nao-confirmado')),
            listOf(unc, 'plain')) : null),
        moreBtn());
      wireClamp(more);
      out.push(more);
    }
    return out;
  }

  /* ---------- NOTAS / METODOLOGIA ---------- */
  function buildNotes() {
    var kinds = T.sourceKinds || {};
    var paras = [];
    [['intro', null], ['researchDateNote', 'Datas de acesso'], ['valuesNote', 'Valores'], ['currencyWarning', 'Moedas'],
      ['dollarSeriesNote', 'Série do dólar'], ['taxSeriesWarning', 'Carga tributária'], ['gdpRevisionWarning', 'Revisões do PIB'],
      ['ruleOfGold', 'Regra de ouro']].forEach(function (d) {
      if (meta[d[0]]) paras.push(h('p', null, d[1] ? h('b', null, d[1] + ': ') : null, str(meta[d[0]])));
    });
    var nSources = Object.keys(srcMap).length;
    var card = h('article', { 'class': 'panel card notes-card', 'data-stop': '' },
      h('div', { 'class': 'cl-body' },
        h('p', { 'class': 'kicker' }, 'Fontes e metodologia'),
        h('h2', { 'class': 'h-slab' }, str(meta.title)),
        paras,
        h('h4', null, 'Tipos de fonte'),
        h('ul', { 'class': 'plain' }, Object.keys(kinds).map(function (k) { return h('li', null, h('b', null, k + ': '), str(kinds[k])); })),
        h('p', { 'class': 'muted' }, totalEventsCount() + ' acontecimentos, ' + nSources + ' fontes catalogadas, pesquisa de ' + str(meta.researchDateLabel) + '.')),
      moreBtn());
    wireClamp(card);
    return card;
  }

  /* ---------- fundos ---------- */
  var IMG = ['00-abertura', '01-itamar', '02-fhc1', '03-fhc2', '04-lula1', '05-lula2', '06-dilma1', '07-dilma2', '08-temer', '09-bolsonaro', '10-lula3'];
  var IMG_BY_ID = { itamar: 1, fhc1: 2, fhc2: 3, lula1: 4, lula2: 5, dilma1: 6, dilma2: 7, temer: 8, bolsonaro: 9, lula3: 10 };
  var bgs = [];
  function buildBgs() {
    for (var i = 0; i <= T.governments.length; i++) {
      var img = h('div', { 'class': 'bg-img' });
      var layer = h('div', { 'class': 'bg' }, img);
      bgsEl.appendChild(layer);
      bgs.push({ layer: layer, img: img, loaded: false, name: '' });
    }
    bgs[0].name = IMG[0];
    T.governments.forEach(function (g, gi) {
      var n = IMG_BY_ID[g.id];
      bgs[gi + 1].name = IMG[n !== undefined ? n : Math.min(gi + 1, IMG.length - 1)];
    });
  }
  function loadBg(i) {
    var b = bgs[i];
    if (!b || b.loaded || !b.name) return;
    b.loaded = true;
    b.img.style.backgroundImage = 'url("imagens/' + b.name + '.jpg")';
  }

  /* ---------- régua de governos ---------- */
  var SHORT = { itamar: 'Itamar', fhc1: 'FHC 1', fhc2: 'FHC 2', lula1: 'Lula 1', lula2: 'Lula 2', dilma1: 'Dilma 1', dilma2: 'Dilma 2', temer: 'Temer', bolsonaro: 'Bolsonaro', lula3: 'Lula 3' };
  var rulerBtns = [];
  var marker = null;
  function buildRuler() {
    T.governments.forEach(function (g, gi) {
      var b = h('button', { type: 'button', 'class': 'rb', 'aria-label': 'Ir para ' + str(g.title || g.name) },
        h('span', { 'class': 'rb-name' }, SHORT[g.id] || str(g.name)),
        h('span', { 'class': 'rb-yr' }, govYears(g)));
      b.addEventListener('click', function () { goTo(govChunks[gi].left); });
      rulerEl.appendChild(b);
      rulerBtns.push(b);
    });
    marker = h('span', { 'class': 'rmark', 'aria-hidden': 'true' });
    rulerEl.appendChild(marker);
  }

  /* ---------- montagem ---------- */
  var coverChunk, notesChunk, creditsChunk;

  function build() {
    buildBgs();
    hudTotal.textContent = String(totalEventsCount());

    coverChunk = addChunk(buildCover(), 'cover', -1);
    track.insertBefore(coverChunk.el, creditsEl);

    T.governments.forEach(function (g, gi) {
      var sec = h('section', { 'class': 'chunk gov', id: 'gov-' + str(g.id || gi), 'data-gov': gi, 'aria-label': str(g.title || g.name) });
      var c = addChunk(sec, 'gov', gi);
      govChunks.push(c);

      var hl = buildHeadline(g, gi);
      sec.appendChild(hl); markStop(hl, c, 'panel');
      var nb = buildNumbers(g);
      sec.appendChild(nb); markStop(nb, c, 'panel');

      sortedEvents(g).forEach(function (e) {
        var ev = buildEvent(e, g, gi);
        sec.appendChild(ev.el);
        ev.chunk = c;
        ev.year = str(e.date).slice(0, 4);
        evs.push(ev);
        markStop(ev.el, c, 'ev');
      });

      var db = buildDebate(g);
      if (db) {
        sec.appendChild(db.el);
        markStop(db.head, c, 'panel');
        markStop(db.duo, c, 'panel');
        if (db.end) markStop(db.end, c, 'panel');
      }
      buildSummary(g).forEach(function (p) { sec.appendChild(p); markStop(p, c, 'panel'); });

      track.insertBefore(sec, creditsEl);
    });

    var nsec = h('section', { 'class': 'chunk notes', 'aria-label': 'Fontes e metodologia' }, buildNotes());
    notesChunk = addChunk(nsec, 'notes', -1);
    track.insertBefore(nsec, creditsEl);
    markStop(nsec.firstChild, notesChunk, 'panel');

    creditsChunk = addChunk(creditsEl, 'credits', -1);
    var cc = creditsEl.querySelector('.credits-card');
    wireClamp(cc);
    markStop(cc, creditsChunk, 'panel');

    markStop(coverChunk.el, coverChunk, 'panel');
    buildRuler();
    totalEvents = evs.length;
  }

  /* ---------- layout ---------- */
  var vw = 0, vh = 0, maxX = 0, totalW = 0;
  var stops = [];
  var rulerW = 0;
  var lastW = -1;
  function curW() { return doc.clientWidth || window.innerWidth; }

  function measure() {
    chunks.forEach(function (c) { c.el.style.transform = 'translate3d(0,0,0)'; c.el.style.visibility = 'visible'; c.vis = true; });
    var acc = 0;
    chunks.forEach(function (c) { c.w = c.el.offsetWidth; c.left = acc; acc += c.w; });
    totalW = acc;
    evs.forEach(function (ev) {
      ev.abs = ev.chunk.left + offsetIn(ev.el, ev.chunk.el);
      ev.w = ev.el.offsetWidth;
      ev.q = -1;
    });
    stops = stopEls.map(function (s) {
      var abs = s.chunk.left + (s.el === s.chunk.el ? 0 : offsetIn(s.el, s.chunk.el));
      var w = s.el.offsetWidth;
      return s.kind === 'ev' ? abs + w / 2 - vw / 2 : abs - 14;
    }).sort(function (a, b) { return a - b; });
    rulerW = rulerEl.clientWidth;
  }

  function setHeights() {
    maxX = Math.max(0, totalW - vw);
    scroller.style.height = (maxX + vh) + 'px';
  }

  function layout(full) {
    var oldMax = maxX;
    var frac = oldMax > 0 ? (window.scrollY || 0) / oldMax : 0;
    vw = curW();
    vh = window.innerHeight;
    doc.style.setProperty('--sh', vh + 'px');
    doc.style.setProperty('--sw', vw + 'px');
    if (full) {
      measure();
      refreshClamps();
    }
    setHeights();
    if (full && oldMax > 0) window.scrollTo(0, Math.round(frac * maxX));
    cur = target = clamp(window.scrollY || 0, 0, maxX);
    renderFrame(cur, true);
  }

  var resizeTimer = null;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      var wChanged = curW() !== lastW;
      lastW = curW();
      layout(wChanged);
      if (!wChanged) refreshClamps();
    }, 120);
  });

  /* ---------- render por frame ---------- */
  var cur = 0, target = 0, running = false;
  var activePeriod = -1, prevPeriod = -1;
  var lastYear = '', lastCount = -1, lastRb = -2;
  var rise = 0;

  function ease(t) { return 1 - Math.pow(1 - t, 3); }

  function renderFrame(x, force) {
    var i, c;
    /* trilhos (chunks) */
    for (i = 0; i < chunks.length; i++) {
      c = chunks[i];
      var cx = c.left - x;
      var vis = cx < vw + 80 && cx + c.w > -80;
      if (vis) {
        c.el.style.transform = 'translate3d(' + Math.round(cx) + 'px,0,0)';
        if (!c.vis) { c.el.style.visibility = 'visible'; c.vis = true; }
      } else if (c.vis) {
        c.el.style.visibility = 'hidden';
        c.vis = false;
      }
    }

    /* fio contínuo */
    ropePattern.style.transform = 'translate3d(' + (-(x % 48)) + 'px,0,0)';

    /* cards: sobem puxados pela linha */
    var from = vw * 0.97, to = vw * 0.5;
    var span = from - to;
    rise = Math.min(vh * 0.34, 280);
    var activeEv = -1;
    for (i = 0; i < evs.length; i++) {
      var ev = evs[i];
      var center = ev.abs + ev.w / 2 - x;
      if (center <= vw * 0.5 + 1) activeEv = i;
      var p = reduce ? 1 : ease(clamp((from - center) / span, 0, 1));
      var q = Math.round(p * 100);
      if (q !== ev.q || force) {
        ev.q = q;
        ev.rise.style.transform = 'translate3d(0,' + ((1 - p) * rise).toFixed(1) + 'px,0) scale(' + (0.94 + 0.06 * p).toFixed(3) + ')';
        ev.rise.style.opacity = String(Math.min(1, p * 2.2).toFixed(2));
        ev.stem.style.transform = 'scaleY(' + p.toFixed(3) + ')';
        ev.dot.style.transform = 'translate(-50%,50%) scale(' + (0.5 + 0.5 * p).toFixed(3) + ')';
      }
    }

    /* governo atual / fundos */
    var look = x + vw * 0.6;
    var period = 0;
    for (i = 0; i < govChunks.length; i++) { if (govChunks[i].left <= look) period = i + 1; }
    if (period !== activePeriod || force) {
      prevPeriod = activePeriod;
      activePeriod = period;
      for (i = 0; i < bgs.length; i++) bgs[i].layer.classList.toggle('on', i === period);
      loadBg(period); loadBg(period + 1); loadBg(period - 1);
    }
    if (!reduce) {
      var b = bgs[activePeriod];
      if (b) {
        var cs = activePeriod === 0 ? coverChunk : govChunks[activePeriod - 1];
        var fr = cs.w > 0 ? clamp((x - cs.left) / cs.w, 0, 1) : 0;
        var amp = vw * 0.05;
        b.img.style.transform = 'translate3d(' + ((0.5 - fr) * amp).toFixed(1) + 'px,0,0) scale(1.08)';
      }
    }

    /* HUD: régua */
    var centerX = x + vw * 0.5;
    var seg = -1;
    for (i = 0; i < govChunks.length; i++) { if (govChunks[i].left <= centerX) seg = i; }
    var posFrac = 0;
    if (seg >= 0) {
      var s0 = govChunks[seg].left;
      var s1 = seg + 1 < govChunks.length ? govChunks[seg + 1].left : notesChunk.left;
      posFrac = (seg + clamp((centerX - s0) / Math.max(1, s1 - s0), 0, 1)) / govChunks.length;
    }
    marker.style.transform = 'translate3d(' + (posFrac * rulerW).toFixed(1) + 'px,0,0)';
    if (seg !== lastRb || force) {
      rulerBtns.forEach(function (b2, k) { b2.classList.toggle('on', k === seg); });
      lastRb = seg;
    }

    /* HUD: ano e contador */
    var n = activeEv + 1;
    var yr = evs.length ? evs[Math.max(0, activeEv)].year : '';
    if (yr !== lastYear) { hudYear.textContent = yr; lastYear = yr; }
    if (n !== lastCount) { hudCount.textContent = String(n); lastCount = n; }
  }

  function tick() {
    var d = target - cur;
    if (reduce || Math.abs(d) < 0.5) cur = target;
    else cur += d * 0.2;
    renderFrame(cur, false);
    if (cur !== target) requestAnimationFrame(tick);
    else running = false;
  }
  function onScroll() {
    target = clamp(window.scrollY || window.pageYOffset || 0, 0, maxX);
    if (!running) { running = true; requestAnimationFrame(tick); }
  }
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- navegação ---------- */
  function goTo(x) {
    x = clamp(Math.round(x), 0, maxX);
    try { window.scrollTo({ top: x, left: 0, behavior: reduce ? 'auto' : 'smooth' }); }
    catch (err) { window.scrollTo(0, x); }
  }
  function step(dir) {
    var y = window.scrollY || 0, i;
    if (dir > 0) {
      for (i = 0; i < stops.length; i++) { if (stops[i] > y + 8) { goTo(stops[i]); return; } }
      goTo(maxX);
    } else {
      for (i = stops.length - 1; i >= 0; i--) { if (stops[i] < y - 8) { goTo(stops[i]); return; } }
      goTo(0);
    }
  }
  window.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    var t = e.target;
    var tag = t && t.tagName ? t.tagName.toLowerCase() : '';
    if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
    var k = e.key;
    if (k === 'ArrowRight' || k === 'ArrowDown' || k === 'PageDown') { e.preventDefault(); step(1); }
    else if (k === 'ArrowLeft' || k === 'ArrowUp' || k === 'PageUp') { e.preventDefault(); step(-1); }
    else if (k === 'Home') { e.preventDefault(); goTo(0); }
    else if (k === 'End') { e.preventDefault(); goTo(maxX); }
  });
  document.getElementById('hud-logo').addEventListener('click', function () { goTo(0); });
  var back = document.getElementById('back-top');
  if (back) back.addEventListener('click', function (e) { e.preventDefault(); goTo(0); });

  function onMotionChange() {
    reduce = !!mqReduce.matches;
    doc.classList.toggle('reduce', reduce);
    renderFrame(cur, true);
  }
  if (mqReduce.addEventListener) mqReduce.addEventListener('change', onMotionChange);
  else if (mqReduce.addListener) mqReduce.addListener(onMotionChange);

  /* ---------- início ---------- */
  build();
  lastW = curW();
  layout(true);
  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(function () { lastW = curW(); layout(true); });
  }
  window.addEventListener('load', function () { layout(true); });

  // autoverificação: todos os eventos do JSON devem estar no DOM
  var rendered = track.querySelectorAll('.ev').length;
  var expected = totalEventsCount();
  doc.setAttribute('data-eventos', rendered + '/' + expected);
  if (rendered !== expected) console.warn('Eventos renderizados: ' + rendered + ' de ' + expected);
})();
