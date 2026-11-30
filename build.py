#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera v1/index.html (versão 1) e timeline.js (dados do site v3) a partir de timeline.json. Sem dependências externas."""

from __future__ import annotations

import json
import sys
from html import escape as html_escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
JSON_PATH = ROOT / "timeline.json"
HTML_PATH = ROOT / "v1" / "index.html"
JS_DATA_PATH = ROOT / "timeline.js"  # lido pelo site v3 (index.html da raiz)
CSS_FALLBACK = ROOT / "styles.css"
# CSS e JS ficam embutidos abaixo (e também podem ser lidos de arquivos
# irmãos, se existirem, para facilitar o ajuste visual).

CSS = r'''
:root {
  --bg: #f3f0e8;
  --bg-elev: #faf8f3;
  --ink: #1c1915;
  --ink-soft: #5a554c;
  --line: #c8c2b6;
  --accent: #3e4638;
  --accent-soft: #5c6554;
  --card: #fffcf6;
  --card-border: #e2dcd0;
  --fato-bg: #2f3530;
  --fato-fg: #f6f3ec;
  --interp-bg: #efe4d0;
  --interp-fg: #5c4520;
  --choque-bg: #e8dfd8;
  --choque-fg: #4a3e38;
  --aberto-bg: #f0e6cc;
  --aberto-fg: #6a5420;
  --pending: #7a746a;
  --focus: #3e4638;
  --link: #2f3d4a;
  --link-hover: #1a242c;
  --radius: 10px;
  --font-serif: "Iowan Old Style", "Palatino Linotype", Palatino, "Book Antiqua", Georgia, "Times New Roman", serif;
  --font-sans: "Segoe UI", system-ui, -apple-system, "Helvetica Neue", Helvetica, Arial, sans-serif;
  --font-mono: ui-monospace, "Cascadia Code", "SF Mono", Menlo, Consolas, monospace;
  --max: 46rem;
  --max-wide: 54rem;
  --space: 1.25rem;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: var(--font-sans);
  font-size: 1rem;
  line-height: 1.6;
  text-rendering: optimizeLegibility;
}
img, svg { max-width: 100%; }
a {
  color: var(--link);
  text-underline-offset: 0.15em;
}
a:hover { color: var(--link-hover); }
a:focus-visible, button:focus-visible, summary:focus-visible {
  outline: 2px solid var(--focus);
  outline-offset: 2px;
}
.skip-link {
  position: absolute;
  left: 0.75rem;
  top: -3rem;
  background: var(--ink);
  color: var(--bg-elev);
  padding: 0.4rem 0.75rem;
  z-index: 100;
  border-radius: 4px;
}
.skip-link:focus { top: 0.75rem; }
.wrap {
  width: min(var(--max-wide), calc(100% - 2rem));
  margin-inline: auto;
}
.wrap-narrow { width: min(var(--max), calc(100% - 2rem)); margin-inline: auto; }

.site-header {
  padding: 2.5rem 0 1.75rem;
}
.eyebrow {
  font-size: 0.75rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--ink-soft);
  margin: 0 0 0.6rem;
  font-weight: 600;
}
.site-header h1 {
  font-family: var(--font-serif);
  font-weight: 600;
  font-size: clamp(1.85rem, 5vw, 2.85rem);
  line-height: 1.15;
  letter-spacing: -0.02em;
  margin: 0 0 1rem;
}
.lede {
  font-size: 1.05rem;
  color: var(--ink);
  max-width: 40rem;
  margin: 0 0 1.25rem;
}
.avisos {
  display: grid;
  gap: 0.65rem;
  margin: 0 0 1.75rem;
  padding: 0;
  list-style: none;
}
.avisos li {
  background: var(--bg-elev);
  border: 1px solid var(--card-border);
  border-radius: var(--radius);
  padding: 0.7rem 0.9rem;
  font-size: 0.9rem;
  color: var(--ink-soft);
}
.avisos strong { color: var(--ink); font-weight: 600; }
.legenda {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem 0.75rem;
  align-items: center;
  margin: 0 0 1.5rem;
  font-size: 0.85rem;
  color: var(--ink-soft);
}
.legenda .selo { font-size: 0.72rem; }

.indice {
  margin: 0 0 0.5rem;
}
.indice h2 {
  font-size: 0.75rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--ink-soft);
  margin: 0 0 0.55rem;
  font-weight: 600;
}
.indice ol {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
}
.indice a {
  display: inline-flex;
  align-items: baseline;
  gap: 0.4rem;
  text-decoration: none;
  border: 1px solid var(--card-border);
  background: var(--card);
  color: var(--ink);
  border-radius: 999px;
  padding: 0.28rem 0.7rem;
  font-size: 0.85rem;
}
.indice a:hover { border-color: var(--accent-soft); }
.indice time { color: var(--ink-soft); font-size: 0.78rem; }
.indice .em-pesquisa {
  color: var(--pending);
  font-size: 0.72rem;
  font-style: italic;
}
.indice .em-curso {
  color: var(--accent);
  font-size: 0.72rem;
  font-style: italic;
  font-weight: 600;
}

.filtros-wrap {
  position: sticky;
  top: 0;
  z-index: 20;
  background: rgba(243, 240, 232, 0.94);
  border-bottom: 1px solid var(--card-border);
  padding: 0.65rem 0;
  backdrop-filter: blur(8px);
}
.filtros {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  align-items: center;
}
.filtros .rotulo {
  font-size: 0.75rem;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--ink-soft);
  font-weight: 600;
  margin-right: 0.25rem;
}
.filtros button {
  font: inherit;
  font-size: 0.82rem;
  color: var(--ink);
  background: var(--card);
  border: 1px solid var(--card-border);
  border-radius: 999px;
  padding: 0.28rem 0.7rem;
  cursor: pointer;
}
.filtros button[aria-pressed="true"] {
  background: var(--accent);
  color: var(--fato-fg);
  border-color: var(--accent);
}
.filtros button:hover { border-color: var(--accent-soft); }
.filtro-status {
  font-size: 0.8rem;
  color: var(--ink-soft);
  margin: 0.35rem 0 0;
  min-height: 1.2em;
}

.selo {
  display: inline-block;
  font-size: 0.68rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  font-weight: 700;
  padding: 0.15rem 0.45rem;
  border-radius: 4px;
  line-height: 1.3;
  vertical-align: middle;
}
.selo-fato { background: var(--fato-bg); color: var(--fato-fg); }
.selo-interpretacao { background: var(--interp-bg); color: var(--interp-fg); }
.selo-choque-externo { background: var(--choque-bg); color: var(--choque-fg); }
.selo-nao-confirmado { background: var(--aberto-bg); color: var(--aberto-fg); }
.selo-em-curso { background: var(--accent); color: var(--fato-fg); margin-left: 0.35rem; }

.governo {
  padding: 2.25rem 0 1rem;
  border-top: 1px solid var(--line);
}
.governo-cabeca { margin-bottom: 1.4rem; }
.governo-cabeca h2 {
  font-family: var(--font-serif);
  font-size: clamp(1.5rem, 3.4vw, 2rem);
  font-weight: 600;
  letter-spacing: -0.02em;
  margin: 0 0 0.25rem;
  line-height: 1.2;
}
.subtitulo {
  margin: 0 0 0.35rem;
  font-size: 1.05rem;
  color: var(--ink-soft);
  font-family: var(--font-serif);
  font-style: italic;
}
.periodo {
  margin: 0;
  color: var(--ink-soft);
  font-size: 0.95rem;
}
.periodo-nota { margin: 0.35rem 0 0; font-size: 0.9rem; color: var(--ink-soft); }

.numeros {
  display: grid;
  grid-template-columns: 1fr;
  gap: 0.7rem;
  margin: 0 0 1rem;
}
@media (min-width: 620px) {
  .numeros { grid-template-columns: 1fr 1fr; }
}
@media (min-width: 900px) {
  .numeros { grid-template-columns: 1fr 1fr 1fr; }
}
.numero {
  background: var(--card);
  border: 1px solid var(--card-border);
  border-radius: var(--radius);
  padding: 0.85rem 0.95rem 0.95rem;
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}
.numero.is-aberto { border-style: dashed; }
.numero h3 {
  margin: 0;
  font-size: 0.72rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-soft);
  font-weight: 700;
}
.numero .headline {
  margin: 0;
  font-family: var(--font-serif);
  font-size: 1.05rem;
  line-height: 1.35;
  font-weight: 600;
}
.numero ul {
  margin: 0.2rem 0 0;
  padding: 0 0 0 1.1rem;
  font-size: 0.85rem;
  color: var(--ink-soft);
}
.numero .fontes-linha, .fontes-linha {
  margin: 0.35rem 0 0;
  font-size: 0.8rem;
}
.valores-nota {
  font-size: 0.85rem;
  color: var(--ink-soft);
  margin: 0 0 1.25rem;
}

details.bloco {
  background: var(--bg-elev);
  border: 1px solid var(--card-border);
  border-radius: var(--radius);
  padding: 0.55rem 0.9rem;
  margin: 0 0 0.7rem;
}
details.bloco summary {
  cursor: pointer;
  font-weight: 600;
  font-size: 0.92rem;
}
details.bloco .corpo { padding: 0.7rem 0 0.35rem; }
.equipe p, .equipe li { font-size: 0.9rem; }
.equipe table, .tabela {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.88rem;
  margin: 0.4rem 0 0.7rem;
}
.equipe th, .equipe td, .tabela th, .tabela td {
  text-align: left;
  vertical-align: top;
  border-bottom: 1px solid var(--card-border);
  padding: 0.4rem 0.5rem 0.4rem 0;
}
.equipe th, .tabela th { font-size: 0.75rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink-soft); }
.notas-tabela { margin: 0; padding: 0 0 0 1.1rem; font-size: 0.85rem; color: var(--ink-soft); }

.resumo {
  background: var(--card);
  border: 1px solid var(--card-border);
  border-radius: var(--radius);
  padding: 1rem 1.1rem 1.15rem;
  margin: 1.1rem 0 1.75rem;
}
.resumo h3 {
  margin: 0 0 0.7rem;
  font-family: var(--font-serif);
  font-size: 1.2rem;
  font-weight: 600;
}
.resumo ol { margin: 0; padding: 0 0 0 1.2rem; }
.resumo li { margin: 0 0 0.55rem; }
.resumo li:last-child { margin-bottom: 0; }

.linha-tempo {
  position: relative;
  margin: 0;
  padding: 0.2rem 0 0.5rem 1.7rem;
}
.linha-tempo::before {
  content: "";
  position: absolute;
  left: 0.4rem;
  top: 0;
  bottom: 0;
  width: 2px;
  background: var(--line);
}
.evento {
  position: relative;
  margin: 0 0 1.15rem;
}
.evento[hidden], .evento.is-hidden { display: none; }
.evento .marco {
  position: absolute;
  left: -1.51rem;
  top: 0.95rem;
  width: 0.7rem;
  height: 0.7rem;
  border-radius: 50%;
  background: var(--bg);
  border: 2px solid var(--accent);
  box-sizing: border-box;
}
.evento.is-marco .marco {
  width: 0.9rem;
  height: 0.9rem;
  left: -1.61rem;
  top: 0.85rem;
  background: var(--accent);
  border-color: var(--accent);
}
.cartao {
  background: var(--card);
  border: 1px solid var(--card-border);
  border-radius: var(--radius);
  padding: 0.9rem 1rem 1.05rem;
}
.evento-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 0.5rem;
  align-items: center;
  margin-bottom: 0.35rem;
}
.evento time, .data-label {
  font-variant-numeric: tabular-nums;
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--accent);
  letter-spacing: 0.02em;
}
.tipos {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
}
.tipo {
  font-size: 0.72rem;
  color: var(--ink-soft);
  border: 1px solid var(--card-border);
  border-radius: 999px;
  padding: 0.05rem 0.45rem;
}
.cartao h3, .cartao h4 {
  font-family: var(--font-serif);
  font-size: 1.15rem;
  font-weight: 600;
  margin: 0 0 0.5rem;
  line-height: 1.3;
}
.campo { margin: 0 0 0.5rem; font-size: 0.95rem; }
.campo:last-child { margin-bottom: 0; }
.campo .rotulo-campo {
  display: block;
  font-size: 0.7rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-soft);
  font-weight: 700;
  margin-bottom: 0.1rem;
}
.bloco-interp {
  background: var(--interp-bg);
  border-radius: 8px;
  padding: 0.65rem 0.75rem;
  margin: 0.55rem 0 0;
}
.bloco-interp .rotulo-campo { color: var(--interp-fg); }
.bloco-interp p { margin: 0.15rem 0 0; }
.aviso-aberto {
  margin: 0.55rem 0 0;
  font-size: 0.85rem;
  color: var(--aberto-fg);
}

.debate, .contexto, .sequencia {
  margin: 1.5rem 0 0;
  padding: 1rem 1.1rem;
  background: var(--bg-elev);
  border: 1px solid var(--card-border);
  border-radius: var(--radius);
}
.debate h3, .contexto h3, .sequencia h3 {
  font-family: var(--font-serif);
  font-size: 1.2rem;
  margin: 0 0 0.6rem;
}
.colunas-debate {
  display: grid;
  gap: 0.85rem;
  margin: 0.85rem 0;
}
@media (min-width: 720px) {
  .colunas-debate { grid-template-columns: 1fr 1fr; }
}
.colunas-debate.lados-3,
.colunas-debate.lados-4 { align-items: start; }
.lado h4 { margin: 0 0 0.45rem; font-size: 0.95rem; }
.lado ul, .contexto ul, .sequencia ul { margin: 0; padding: 0 0 0 1.1rem; }
.lado li, .contexto li, .sequencia li { margin: 0 0 0.6rem; }
.conclusao { font-size: 0.95rem; margin: 0.6rem 0 0; }

.governo.is-pendente {
  padding: 0.85rem 0;
  border-top: 1px dashed var(--line);
}
.governo.is-pendente .governo-cabeca {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 0.4rem 0.9rem;
  margin: 0;
}
.governo.is-pendente h2 {
  font-size: 1.1rem;
  font-family: var(--font-sans);
  letter-spacing: 0;
  font-weight: 600;
}
.governo.is-pendente .periodo { font-size: 0.88rem; }
.status-pendente {
  color: var(--pending);
  font-style: italic;
  font-size: 0.85rem;
  margin: 0;
}

.fontes-site {
  padding: 2.25rem 0 3.5rem;
  border-top: 1px solid var(--line);
}
.fontes-site h2 {
  font-family: var(--font-serif);
  font-size: 1.6rem;
  margin: 0 0 0.4rem;
}
.fontes-site .intro-fontes { color: var(--ink-soft); margin: 0 0 1rem; font-size: 0.92rem; }
.lista-fontes { list-style: none; margin: 0; padding: 0; }
.lista-fontes > li {
  padding: 0.7rem 0;
  border-top: 1px solid var(--card-border);
}
.lista-fontes .codigo {
  font-family: var(--font-mono);
  font-size: 0.85rem;
  font-weight: 700;
  margin-right: 0.4rem;
}
.lista-fontes .kind {
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--ink-soft);
  margin-right: 0.4rem;
}
.lista-fontes .titulo-fonte { font-size: 0.95rem; }
.lista-fontes .links-fonte { margin: 0.25rem 0 0; padding: 0 0 0 1.1rem; font-size: 0.88rem; }
.lista-fontes .nota-fonte { margin: 0.25rem 0 0; font-size: 0.85rem; color: var(--ink-soft); }
.tipos-fonte { font-size: 0.85rem; color: var(--ink-soft); margin: 0 0 1rem; }
.rodape-nota { margin: 1.25rem 0 0; font-size: 0.82rem; color: var(--ink-soft); }

.fonte-chip {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  text-decoration: none;
  border-bottom: 1px solid currentColor;
  margin-right: 0.25rem;
}
.vazio-filtro {
  font-size: 0.9rem;
  color: var(--ink-soft);
  font-style: italic;
  margin: 0 0 1rem;
}

@media print {
  .filtros-wrap, .skip-link { display: none; }
  body { background: #fff; color: #000; }
  .cartao, .numero, .resumo, .debate { break-inside: avoid; }
  a { color: inherit; text-decoration: underline; }
}

'''

JS = r'''
(function () {
  var buttons = Array.prototype.slice.call(document.querySelectorAll("[data-filter]"));
  var events = Array.prototype.slice.call(document.querySelectorAll(".evento[data-types]"));
  var status = document.getElementById("filtro-status");
  var emptyNotes = Array.prototype.slice.call(document.querySelectorAll("[data-empty-filter]"));

  function selectedTypes() {
    return buttons
      .filter(function (b) { return b.getAttribute("data-filter") !== "todos" && b.getAttribute("aria-pressed") === "true"; })
      .map(function (b) { return b.getAttribute("data-filter"); });
  }

  function apply() {
    var types = selectedTypes();
    var visible = 0;
    events.forEach(function (el) {
      var evTypes = (el.getAttribute("data-types") || "").split(/\s+/).filter(Boolean);
      var show = types.length === 0 || evTypes.some(function (t) { return types.indexOf(t) !== -1; });
      el.hidden = !show;
      if (show) visible += 1;
    });
    emptyNotes.forEach(function (note) {
      var section = note.closest(".governo");
      if (!section) return;
      var sectionEvents = Array.prototype.slice.call(section.querySelectorAll(".evento[data-types]"));
      var anyVisible = sectionEvents.some(function (el) { return !el.hidden; });
      note.hidden = sectionEvents.length === 0 || anyVisible;
    });
    if (!status) return;
    if (types.length === 0) {
      status.textContent = "Mostrando todos os " + events.length + " eventos pesquisados.";
    } else {
      status.textContent = "Mostrando " + visible + " de " + events.length + " eventos.";
    }
  }

  buttons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var isTodos = btn.getAttribute("data-filter") === "todos";
      if (isTodos) {
        buttons.forEach(function (b) {
          b.setAttribute("aria-pressed", b.getAttribute("data-filter") === "todos" ? "true" : "false");
        });
      } else {
        var pressed = btn.getAttribute("aria-pressed") === "true";
        btn.setAttribute("aria-pressed", pressed ? "false" : "true");
        var any = selectedTypes().length > 0;
        buttons.forEach(function (b) {
          if (b.getAttribute("data-filter") === "todos") {
            b.setAttribute("aria-pressed", any ? "false" : "true");
          }
        });
      }
      apply();
    });
  });

  apply();
})();

'''


def e(value: object) -> str:
    if value is None:
        return ""
    return html_escape(str(value), quote=True)


def load_data() -> dict:
    with JSON_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def type_label(data: dict, type_id: str) -> str:
    for item in data.get("eventTypes", []):
        if item["id"] == type_id:
            return item["label"]
    return type_id


def source_map(data: dict) -> dict:
    return {s["id"]: s for s in data.get("sources", [])}


def fonte_chips(ids: list | None, smap: dict) -> str:
    if not ids:
        return ""
    parts = []
    for sid in ids:
        src = smap.get(sid, {})
        title = src.get("title") or sid
        parts.append(
            f'<a class="fonte-chip" href="#fonte-{e(sid)}" title="{e(title)}">{e(sid)}</a>'
        )
    return '<span class="fontes-linha">Fontes: ' + " ".join(parts) + "</span>"


def selo(kind: str) -> str:
    labels = {
        "fato": "Fato",
        "interpretacao": "Interpretação",
        "choque-externo": "Choque externo",
        "nao-confirmado": "Não confirmado",
        "em-curso": "Em curso",
    }
    return f'<span class="selo selo-{e(kind)}">{e(labels.get(kind, kind))}</span>'


def render_badges(event: dict) -> str:
    bits = []
    for b in event.get("badges") or []:
        if b == "fato":
            bits.append(selo("fato"))
        elif b in ("interpretacao", "interpretação"):
            bits.append(selo("interpretacao"))
        elif b in ("choque-externo", "choque_externo"):
            bits.append(selo("choque-externo"))
    if event.get("unconfirmed"):
        bits.append(selo("nao-confirmado"))
    if event.get("interpretations") and "interpretacao" not in (event.get("badges") or []) and "interpretação" not in (event.get("badges") or []):
        # The interpretation block has its own seal; no extra badge here unless already present.
        pass
    return "".join(bits)


def p(text: str, cls: str | None = None) -> str:
    class_attr = f' class="{e(cls)}"' if cls else ""
    return f"<p{class_attr}>{e(text)}</p>"


def render_event(event: dict, data: dict, smap: dict) -> str:
    types = event.get("types") or []
    type_attr = e(" ".join(types))
    milestone = " is-marco" if event.get("milestone") else ""
    date_label = event.get("dateLabel") or event.get("date") or ""
    datetime_attr = event.get("date") or ""
    type_pills = "".join(
        f'<span class="tipo">{e(type_label(data, t))}</span>' for t in types
    )
    who = event.get("who")
    effect = event.get("effect")
    facts = event.get("facts") or []
    interps = event.get("interpretations") or []
    unconfirmed_note = event.get("unconfirmedNote")

    fields = []
    fields.append(
        f'<div class="campo"><span class="rotulo-campo">O que foi decidido</span><p>{e(event.get("what") or "")}</p></div>'
    )
    if who:
        fields.append(
            f'<div class="campo"><span class="rotulo-campo">Quem decidiu</span><p>{e(who)}</p></div>'
        )
    if effect:
        fields.append(
            f'<div class="campo"><span class="rotulo-campo">Efeito medido</span><p>{e(effect)}</p></div>'
        )
    for fact in facts:
        fields.append(f'<div class="campo"><p>{e(fact)}</p></div>')
    if unconfirmed_note:
        fields.append(f'<p class="aviso-aberto">{selo("nao-confirmado")} {e(unconfirmed_note)}</p>')
    interp_html = []
    for item in interps:
        who_i = item.get("who") or "Interpretação"
        text = item.get("text") or ""
        interp_html.append(
            f'<div class="bloco-interp">{selo("interpretacao")}'
            f'<span class="rotulo-campo"> {e(who_i)}</span>'
            f"<p>{e(text)}</p></div>"
        )
    time_el = (
        f'<time datetime="{e(datetime_attr)}">{e(date_label)}</time>'
        if datetime_attr
        else f'<span class="data-label">{e(date_label)}</span>'
    )
    ev_id = event.get("id") or ""
    id_attr = f' id="{e(ev_id)}"' if ev_id else ""
    return (
        f'<article class="evento{milestone}"{id_attr} data-types="{type_attr}">'
        f'<span class="marco" aria-hidden="true"></span>'
        f'<div class="cartao">'
        f'<div class="evento-meta">{time_el}{render_badges(event)}'
        f'<span class="tipos">{type_pills}</span></div>'
        f'<h3>{e(event.get("title") or "")}</h3>'
        + "".join(fields)
        + "".join(interp_html)
        + fonte_chips(event.get("sources"), smap)
        + "</div></article>"
    )


def render_numbers(numbers: dict, smap: dict) -> str:
    if not numbers:
        return ""
    cards = []
    for item in numbers.get("items") or []:
        aberto = " is-aberto" if item.get("unconfirmed") else ""
        lines = "".join(f"<li>{e(line)}</li>" for line in (item.get("lines") or []))
        note = ""
        if item.get("unconfirmedNote"):
            note = f'<p class="aviso-aberto">{selo("nao-confirmado")} {e(item["unconfirmedNote"])}</p>'
        badge = selo("nao-confirmado") if item.get("unconfirmed") else ""
        cards.append(
            f'<article class="numero{aberto}">'
            f'<h3>{e(item.get("label") or item.get("shortLabel") or "")} {badge}</h3>'
            f'<p class="headline">{e(item.get("headline") or "")}</p>'
            f'{"<ul>" + lines + "</ul>" if lines else ""}'
            f"{note}"
            f'{fonte_chips(item.get("sources"), smap)}'
            f"</article>"
        )
    tables_html = []
    for table in numbers.get("detailTables") or []:
        cols = table.get("columns") or []
        head = "".join(f"<th scope='col'>{e(c)}</th>" for c in cols)
        rows = []
        for row in table.get("rows") or []:
            rows.append("<tr>" + "".join(f"<td>{e(cell)}</td>" for cell in row) + "</tr>")
        notes = "".join(f"<li>{e(n)}</li>" for n in (table.get("notes") or []))
        tables_html.append(
            f"<h4>{e(table.get('title') or '')}</h4>"
            f"{fonte_chips(table.get('sources'), smap)}"
            f'<div style="overflow-x:auto"><table class="tabela"><thead><tr>{head}</tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table></div>"
            + (f'<ul class="notas-tabela">{notes}</ul>' if notes else "")
        )
    others = "".join(
        f'<p>{e(item.get("text") or "")} {fonte_chips(item.get("sources"), smap)}</p>'
        for item in (numbers.get("otherNumbers") or [])
    )
    details = ""
    if tables_html or others:
        details = (
            '<details class="bloco"><summary>Números em detalhe</summary>'
            f'<div class="corpo">{"".join(tables_html)}{others}</div></details>'
        )
    values_note = numbers.get("valuesNote") or ""
    series_warning = numbers.get("seriesWarning") or ""
    note_html = ""
    if values_note:
        note_html += f'<p class="valores-nota">{e(values_note)}</p>'
    if series_warning:
        note_html += f'<p class="valores-nota"><strong>Séries diferentes, números não comparáveis.</strong> {e(series_warning)}</p>'
    return f'<div class="numeros">{"".join(cards)}</div>{note_html}{details}'


def render_team(gov: dict, smap: dict) -> str:
    team = gov.get("team") or []
    if not team and not gov.get("teamNotes"):
        return ""
    rows = []
    for member in team:
        flag = ""
        if member.get("unconfirmed"):
            flag = " " + selo("nao-confirmado")
        rows.append(
            "<tr>"
            f"<th scope='row'>{e(member.get('role') or '')}</th>"
            f"<td>{e(member.get('who') or '')}{flag}</td>"
            f"<td>{e(member.get('period') or '')}</td>"
            f"<td>{fonte_chips(member.get('sources'), smap)}</td>"
            "</tr>"
        )
    notes = "".join(f"<li>{e(n)}</li>" for n in (gov.get("teamNotes") or []))
    return (
        '<details class="bloco equipe"><summary>Quem era quem</summary>'
        '<div class="corpo">'
        '<table class="tabela"><thead><tr>'
        "<th scope='col'>Cargo</th><th scope='col'>Quem</th>"
        "<th scope='col'>Período</th><th scope='col'>Fonte</th>"
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table>"
        f'{"<ul>" + notes + "</ul>" if notes else ""}'
        f'{fonte_chips(gov.get("teamSources"), smap)}'
        "</div></details>"
    )


def render_debate(debate: dict, smap: dict, gov_id: str = "") -> str:
    if not debate:
        return ""

    def side(block: dict | None) -> str:
        if not block:
            return ""
        items = []
        for it in block.get("items") or []:
            items.append(
                f"<li><strong>{e(it.get('who') or '')}.</strong> {e(it.get('text') or '')} "
                f"{fonte_chips(it.get('sources'), smap)}</li>"
            )
        return (
            f'<div class="lado"><h4>{selo("interpretacao")} {e(block.get("label") or "")}</h4>'
            f"<ul>{''.join(items)}</ul></div>"
        )

    extras = []
    for note in debate.get("otherNotes") or []:
        extras.append(
            f'<div class="bloco-interp">{selo("interpretacao")}'
            f'<span class="rotulo-campo"> {e(note.get("title") or "")} — {e(note.get("who") or "")}</span>'
            f'<p>{e(note.get("text") or "")}</p>{fonte_chips(note.get("sources"), smap)}</div>'
        )
    sides = list(debate.get("sides") or [])
    if not sides:
        if debate.get("inFavor"):
            sides.append(debate["inFavor"])
        if debate.get("against"):
            sides.append(debate["against"])
    sides_html = "".join(side(s) for s in sides)
    n_sides = len(sides)
    cols_class = "colunas-debate"
    if n_sides >= 3:
        cols_class += f" lados-{n_sides}"
    did = "debate-titulo-" + (gov_id or "geral")
    return (
        f'<section class="debate" aria-labelledby="{did}">'
        f'{selo("interpretacao")} <h3 id="{did}" style="display:inline">{e(debate.get("title") or "Debate")}</h3>'
        f'{p(debate.get("intro") or "")}'
        f'<div class="campo"><span class="rotulo-campo">O que é fato</span>'
        f'{p(debate.get("factsLead") or "")}{fonte_chips(debate.get("factsSources"), smap)}</div>'
        f'<div class="{cols_class}">{sides_html}</div>'
        + "".join(extras)
        + (f'<p class="conclusao">{e(debate.get("conclusion") or "")}</p>' if debate.get("conclusion") else "")
        + "</section>"
    )


def render_government(gov: dict, data: dict, smap: dict) -> str:
    gid = gov["id"]
    status = gov.get("status") or "em-pesquisa"
    period = gov.get("period") or {}
    if status != "pronto":
        return (
            f'<section class="governo is-pendente" id="{e(gid)}" aria-labelledby="titulo-{e(gid)}">'
            f'<header class="governo-cabeca">'
            f'<h2 id="titulo-{e(gid)}">{e(gov.get("title") or gov.get("name") or gid)}</h2>'
            f'<p class="periodo">{e(period.get("label") or "")}</p>'
            f'<p class="status-pendente">Em pesquisa</p>'
            f"</header></section>"
        )

    events = gov.get("events") or []
    events_html = "".join(render_event(ev, data, smap) for ev in events)
    summary_items = "".join(f"<li>{e(line)}</li>" for line in (gov.get("summary") or []))
    summary = ""
    if summary_items:
        summary = (
            f'<section class="resumo" aria-labelledby="resumo-{e(gid)}">'
            f'<h3 id="resumo-{e(gid)}">{e(gov.get("summaryTitle") or "O que mais pesou")}</h3>'
            f"<ol>{summary_items}</ol></section>"
        )
    ext = gov.get("externalContext") or []
    ext_html = ""
    if ext:
        ext_html = (
            '<section class="contexto"><h3>Choques e contexto que não foram decisões do governo</h3>'
            "<ul>" + "".join(f"<li>{e(x)}</li>" for x in ext) + "</ul>"
            + fonte_chips(gov.get("externalContextSources"), smap)
            + "</section>"
        )
    seq = gov.get("sequenceNotes") or []
    seq_html = ""
    if seq:
        items = "".join(
            f"<li><strong>{e(s.get('dateLabel') or '')}.</strong> {e(s.get('text') or '')} "
            f"{fonte_chips(s.get('sources'), smap)}</li>"
            for s in seq
        )
        seq_html = (
            '<section class="sequencia"><h3>Fora do período — só para dar sequência</h3>'
            f"<ul>{items}</ul></section>"
        )
    unconfirmed = gov.get("unconfirmed") or []
    unc_html = ""
    if unconfirmed:
        unc_html = (
            '<details class="bloco"><summary>O que fica “não confirmado” neste governo</summary>'
            '<div class="corpo"><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in unconfirmed)
            + "</ul></div></details>"
        )
    subtitle = f'<p class="subtitulo">{e(gov.get("subtitle"))}</p>' if gov.get("subtitle") else ""
    note = f'<p class="periodo-nota">{e(period.get("note"))}</p>' if period.get("note") else ""
    empty = '<p class="vazio-filtro" data-empty-filter hidden>Nenhum evento deste tipo neste governo.</p>'
    return (
        f'<section class="governo" id="{e(gid)}" aria-labelledby="titulo-{e(gid)}">'
        f'<header class="governo-cabeca">'
        f'<h2 id="titulo-{e(gid)}">{e(gov.get("title") or gov.get("name") or gid)}'
        f'{selo("em-curso") if gov.get("ongoing") else ""}</h2>'
        f"{subtitle}"
        f'<p class="periodo">{e(gov.get("president") or "")} · {e(period.get("label") or "")}</p>'
        f"{note}</header>"
        f"{render_numbers(gov.get('numbers') or {}, smap)}"
        f"{render_team(gov, smap)}"
        f"{summary}"
        f'<div class="linha-tempo">{events_html}</div>{empty}'
        f"{render_debate(gov.get('debate') or {}, smap, gov.get('id') or '')}"
        f"{ext_html}{seq_html}{unc_html}"
        f"</section>"
    )


def render_sources(data: dict) -> str:
    kinds = data.get("sourceKinds") or {}
    kinds_line = " · ".join(f"{k}: {v}" for k, v in kinds.items())
    items = []
    for src in data.get("sources") or []:
        sid = src["id"]
        links = src.get("links") or []
        link_lis = "".join(
            f'<li><a href="{e(lk.get("url"))}" rel="noopener noreferrer">{e(lk.get("title") or lk.get("url"))}</a></li>'
            for lk in links
        )
        note = f'<p class="nota-fonte">{e(src["note"])}</p>' if src.get("note") else ""
        items.append(
            f'<li id="fonte-{e(sid)}">'
            + f'<span class="codigo">{e(sid)}</span>'
            + f'<span class="kind">{e(src.get("kind") or "")}</span>'
            + f'<span class="titulo-fonte">{e(src.get("title") or "")}</span>'
            + (f'<ul class="links-fonte">{link_lis}</ul>' if link_lis else "")
            + f"{note}</li>"
        )
    meta = data.get("meta") or {}
    return (
        '<footer class="fontes-site wrap" id="fontes">'
        "<h2>Fontes</h2>"
        f'<p class="intro-fontes">{e(meta.get("researchDateNote") or "")}</p>'
        f'<p class="tipos-fonte">{e(kinds_line)}</p>'
        f'<ul class="lista-fontes">{"".join(items)}</ul>'
        f'<p class="rodape-nota">{e(meta.get("valuesNote") or "")} {e(meta.get("dollarSeriesNote") or "")}</p>'
        "</footer>"
    )


def render_toc(governments: list) -> str:
    items = []
    for gov in governments:
        period = (gov.get("period") or {}).get("label") or ""
        pending = ""
        if gov.get("ongoing") and gov.get("status") == "pronto":
            pending = ' <span class="em-curso">em curso</span>'
        elif gov.get("status") != "pronto":
            pending = ' <span class="em-pesquisa">em pesquisa</span>'
        items.append(
            f'<li><a href="#{e(gov["id"])}">{e(gov.get("name") or gov["id"])} '
            f"<time>{e(period)}</time>{pending}</a></li>"
        )
    return (
        '<nav class="indice" aria-label="Governos">'
        "<h2>Governos</h2>"
        f"<ol>{''.join(items)}</ol></nav>"
    )


def render_filters(data: dict) -> str:
    buttons = [
        '<button type="button" data-filter="todos" aria-pressed="true">Todos</button>'
    ]
    for item in data.get("eventTypes") or []:
        buttons.append(
            f'<button type="button" data-filter="{e(item["id"])}" aria-pressed="false">{e(item["label"])}</button>'
        )
    return (
        '<div class="filtros-wrap"><div class="wrap">'
        '<div class="filtros" role="group" aria-label="Filtrar eventos por tipo">'
        '<span class="rotulo" id="filtro-rotulo">Filtrar</span>'
        + "".join(buttons)
        + '</div><p class="filtro-status" id="filtro-status" role="status" aria-live="polite"></p>'
        "</div></div>"
    )


def build_html(data: dict, css: str, js: str) -> str:
    meta = data.get("meta") or {}
    title = meta.get("title") or "A história econômica do Real"
    description = meta.get("description") or ""
    og_title = meta.get("ogTitle") or title
    og_desc = meta.get("ogDescription") or description
    locale = meta.get("locale") or "pt_BR"
    lang = meta.get("language") or "pt-BR"
    smap = source_map(data)
    governments = data.get("governments") or []
    body_govs = "".join(render_government(g, data, smap) for g in governments)
    avisos = []
    if meta.get("ruleOfGold"):
        avisos.append(f"<li>{e(meta['ruleOfGold'])}</li>")
    if meta.get("valuesNote"):
        avisos.append(f"<li><strong>Valores nominais.</strong> {e(meta['valuesNote'])}</li>")
    if meta.get("currencyWarning"):
        avisos.append(f"<li><strong>Atenção às moedas.</strong> {e(meta['currencyWarning'])}</li>")
    if meta.get("dollarSeriesNote"):
        avisos.append(f"<li>{e(meta['dollarSeriesNote'])}</li>")
    if meta.get("gdpRevisionWarning"):
        avisos.append(f"<li><strong>Revisão do PIB (2007).</strong> {e(meta['gdpRevisionWarning'])}</li>")
    if meta.get("taxSeriesWarning"):
        avisos.append(f"<li><strong>Carga tributária.</strong> {e(meta['taxSeriesWarning'])}</li>")
    return f"""<!DOCTYPE html>
<html lang="{e(lang)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <meta name="description" content="{e(description)}">
  <meta name="color-scheme" content="light">
  <meta property="og:title" content="{e(og_title)}">
  <meta property="og:description" content="{e(og_desc)}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{e(locale)}">
  <meta name="twitter:card" content="summary">
  <meta name="twitter:title" content="{e(og_title)}">
  <meta name="twitter:description" content="{e(og_desc)}">
  <style>
{css}
  </style>
</head>
<body>
  <a class="skip-link" href="#conteudo">Ir para o conteúdo</a>
  <header class="site-header">
    <div class="wrap">
      <p class="eyebrow">Linha do tempo</p>
      <h1>{e(title)}</h1>
      <p class="lede">{e(meta.get("intro") or description)}</p>
      <ul class="avisos">{''.join(avisos)}</ul>
      <p class="legenda">Selos usados na linha do tempo:
        {selo("fato")} {selo("interpretacao")} {selo("choque-externo")} {selo("nao-confirmado")}
      </p>
      {render_toc(governments)}
    </div>
  </header>
  {render_filters(data)}
  <main id="conteudo" class="wrap">
    {body_govs}
  </main>
  {render_sources(data)}
  <script>
{js}
  </script>
</body>
</html>
"""


def resolve_assets() -> tuple[str, str]:
    css = CSS.strip()
    js = JS.strip()
    # Prefer bundled strings; if empty, try sibling files used while authoring.
    if not css:
        for candidate in (ROOT / "styles.css", Path("/tmp/historia-site/styles.css")):
            if candidate.exists():
                css = candidate.read_text(encoding="utf-8")
                break
    if not js:
        for candidate in (ROOT / "page.js", Path("/tmp/historia-site/page.js")):
            if candidate.exists():
                js = candidate.read_text(encoding="utf-8")
                break
    if not css or not js:
        raise SystemExit("CSS ou JS não encontrados para embutir no HTML.")
    return css, js


def main() -> int:
    if not JSON_PATH.exists():
        print(f"Arquivo não encontrado: {JSON_PATH}", file=sys.stderr)
        return 1
    data = load_data()
    css, js = resolve_assets()
    html = build_html(data, css, js)
    HTML_PATH.parent.mkdir(parents=True, exist_ok=True)
    HTML_PATH.write_text(html, encoding="utf-8")
    print(f"Gerado {HTML_PATH} ({HTML_PATH.stat().st_size} bytes)")
    JS_DATA_PATH.write_text(
        "window.TIMELINE = " + json.dumps(data, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"Gerado {JS_DATA_PATH} ({JS_DATA_PATH.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
