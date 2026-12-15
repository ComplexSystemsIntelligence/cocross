# ruff: noqa: E501
"""Self-contained interactive HTML view of a co-ordered schema.

:func:`to_html` writes one HTML file with the data embedded as JSON, the
views drawn as inline SVG by a short plain JavaScript program, and no
external resources (no CDN, no network), so the page opens offline and can
be mailed or archived.  The page has two linked views: the tables (every
relation in its block of the mosaic) and the layers (every set as a vertical
list, links between neighbouring layers).  Hovering over an element
highlights its links and partners in both views; tooltips give labels and
weights.  Clicking an element pins it to the front of its set and re-runs a
small barycentre sweep in the browser, so the other elements follow (a human
in the loop); the table of crossings is updated after every pin.
"""

from __future__ import annotations

import html as _html
import json
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import scipy.sparse as sp

from ._style import get_theme

__all__ = ["to_html"]

_PIN_LIMIT = 2000  # elements: above this the page does not re-order in the browser


def _payload(model: Any, cells: Any, sets: Sequence[str] | None, max_elements: int, max_links: int,
             theme: Any) -> dict[str, Any]:
    from ..metrics import expected_crossings
    from .layered import _layer_path
    from .static import _bin_map, _cell_ids, _labels, _oriented, _resolve

    schema, orders, ratios = _resolve(model)
    crossings = dict(getattr(model, "crossings_", {}) or {})
    if any(r.name not in crossings for r in schema.relations):
        from ..metrics import relation_crossings

        for r in schema.relations:
            crossings.setdefault(r.name, float(relation_crossings(r, orders)))
    names = list(sets) if sets is not None else list(schema.sets)
    sizes = np.array([schema.sets[s].n for s in names])
    total = int(sizes.sum())
    binned = total > max_elements
    nb = np.maximum(1, np.round(sizes * max_elements / max(total, 1)).astype(int)) if binned else sizes
    nb = np.minimum(nb, sizes)
    ids = _cell_ids(cells, schema, orders)
    out_sets = []
    for s, n_s, b in zip(names, sizes, nb):
        lab = _labels(schema, s, orders[s])
        w = schema.sets[s].weights
        wv = None if w is None else np.asarray(w, float)[orders[s]]
        if binned and b < n_s:
            bins = _bin_map(int(n_s), int(b))
            first = np.r_[0, np.flatnonzero(np.diff(bins)) + 1]
            last = np.r_[first[1:] - 1, n_s - 1]
            lab = [f"{lab[a]} … {lab[c]} ({c - a + 1})" if c > a else lab[a] for a, c in zip(first, last)]
            if wv is not None:
                wv = np.bincount(bins, weights=wv, minlength=int(b))
        cid = ids.get(s)
        if cid is not None and binned and b < n_s:
            bins = _bin_map(int(n_s), int(b))
            cid = np.array([np.bincount(cid[bins == k] + 1).argmax() - 1 for k in range(int(b))])
        out_sets.append({"name": s, "n": int(n_s), "m": int(b), "labels": lab,
                         "cells": None if cid is None else [int(x) for x in cid],
                         "weights": None if wv is None else [float(np.round(x, 6)) for x in wv]})
    rels = []
    per = max(200, max_links // max(1, len(schema.relations)))
    dropped = 0
    for r in schema.relations:
        if r.source not in names or r.target not in names:
            continue
        a, b = r.source, r.target
        m = sp.coo_matrix(_oriented(r, a))
        pa = np.empty(m.shape[0], int)
        pa[orders[a]] = np.arange(m.shape[0])
        pb = np.empty(m.shape[1], int)
        pb[orders[b]] = np.arange(m.shape[1])
        ra, rb, w = pa[m.row], pb[m.col], m.data.astype(float)
        if binned:
            ia, ib = names.index(a), names.index(b)
            ra = _bin_map(m.shape[0], int(nb[ia]))[ra]
            rb = _bin_map(m.shape[1], int(nb[ib]))[rb]
            agg = sp.coo_matrix((w, (ra, rb)), shape=(int(nb[ia]), int(nb[ib])))
            agg.sum_duplicates()
            ra, rb, w = agg.row, agg.col, agg.data
        keep = np.flatnonzero(w != 0)
        complete = True
        if len(keep) > per:
            keep = keep[np.argsort(-np.abs(w[keep]), kind="stable")[:per]]
            dropped += len(w) - per
            complete = False
        aw = np.abs(w)
        wmax = float(np.quantile(aw, 0.95) if binned and len(aw) > 20 else aw.max()) if len(aw) else 1.0
        links = [[int(ra[e]), int(rb[e]), float(np.round(w[e], 6))] for e in keep]
        rels.append({
            "name": r.name, "source": a, "target": b, "role": r.role, "signed": bool(r.signed),
            "oneMode": bool(r.one_mode), "ratio": float(ratios.get(r.name, float("nan"))),
            "crossings": float(crossings.get(r.name, float("nan"))), "nnz": int(r.matrix.nnz),
            "expected": float(expected_crossings(r.matrix)), "strength": float(r.strength),
            "complete": bool(complete and not binned),
            "binary": bool(len(aw) == 0 or np.allclose(aw, aw[0])),
            "shape": [int(r.matrix.shape[0]), int(r.matrix.shape[1])], "wmax": wmax, "links": links,
        })
    th = get_theme(theme)
    linked = [s for s in names if any(s in (r["source"], r["target"]) for r in rels)]
    layers = _layer_path(schema, linked) if linked else []
    return {
        "sets": out_sets, "relations": rels, "binned": bool(binned), "dropped": int(dropped),
        "kind": schema.kind(), "objective": float(getattr(model, "objective_", float("nan"))),
        "layers": layers, "canPin": bool(not binned and total <= _PIN_LIMIT),
        "theme": {"seq": list(th.seq), "pos": th.pos, "neg": th.neg, "mid": th.mid, "paper": th.paper,
                  "ink": th.ink, "muted": th.muted, "brand": th.brand, "accent": th.accent, "grid": th.grid,
                  "cat": list(th.categorical)},
    }


_CSS = """
:root{--ink:%(ink)s;--muted:%(muted)s;--brand:%(brand)s;--accent:%(accent)s;--paper:%(paper)s;
--grid:%(grid)s;--neg:%(neg)s;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--ink)}
body{margin:0;background:#fff}
header{padding:14px 20px 6px;border-bottom:3px solid var(--brand)}
h1{font-size:19px;margin:0 0 4px;color:var(--brand)}
h3{font-size:14px;margin:4px 0 6px;color:var(--brand)}
.sub{color:var(--muted);font-size:13px}
.bar{display:flex;flex-wrap:wrap;gap:16px;align-items:center;padding:8px 20px;border-bottom:1px solid var(--grid);
font-size:13px;background:var(--paper)}
.bar label{cursor:pointer;white-space:nowrap}
.bar input[type=search]{padding:3px 6px;border:1px solid #c9d0d6;border-radius:4px;font-size:13px}
.bar button{padding:3px 10px;border:1px solid var(--brand);border-radius:4px;background:#fff;color:var(--brand);
cursor:pointer}
.bar button:disabled{opacity:.4;cursor:default}
main{display:flex;flex-wrap:wrap;gap:22px;padding:14px 20px;align-items:flex-start}
.panel{max-width:100%%}
.scroll{overflow:auto;max-width:100%%;border:1px solid var(--grid);border-radius:6px}
#info{flex:1 1 100%%;font-size:13px}
table{border-collapse:collapse;width:100%%;max-width:980px;font-size:12.5px}
th{text-align:left;color:var(--muted);font-weight:600;border-bottom:1px solid #c9d0d6;padding:4px 6px}
td{padding:4px 6px;border-bottom:1px solid var(--grid);font-variant-numeric:tabular-nums}
td.num{text-align:right;white-space:nowrap}
td.better{color:#007a52;font-weight:600} td.worse{color:var(--neg);font-weight:600}
.rbar{height:8px;border-radius:2px;background:var(--brand);display:inline-block;vertical-align:middle}
#tip{position:fixed;pointer-events:none;background:#fff;border:1px solid #c9d0d6;border-radius:5px;
padding:6px 8px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.12);display:none;max-width:320px;z-index:9}
#tip b{color:var(--brand)}
svg text{font-size:10px;fill:var(--ink)}
svg .lab{cursor:pointer}
svg .lab:hover{fill:var(--accent)}
svg .setname{font-weight:700;fill:var(--brand);font-size:12px}
svg rect.lk,svg line.ln,svg path.ln{cursor:pointer}
svg line.deco,svg .deco{pointer-events:none}
svg.focus rect.lk{opacity:.12}
svg.focus rect.lk.hl{opacity:1;stroke:var(--ink);stroke-width:.6}
svg.focus .ln{stroke-opacity:.07}
svg.focus .ln.hl{stroke-opacity:1;stroke-width:2.2}
svg.focus .lab{opacity:.35}
svg.focus .lab.hl{opacity:1;fill:var(--accent);font-weight:700}
svg.focus .lab.self{opacity:1;fill:var(--brand);font-weight:700}
svg .lab.pin{fill:var(--brand);font-weight:700;text-decoration:underline}
svg .node.pin{stroke:var(--brand);stroke-width:2}
svg.focus .node{opacity:.35} svg.focus .node.hl,svg.focus .node.self{opacity:1}
.legend{display:flex;gap:6px;align-items:center;margin:8px 0;color:var(--muted);font-size:12px}
.sw{width:90px;height:10px;border-radius:2px}
.note{color:var(--muted);font-size:12px;margin:6px 0}
#status{min-height:1.3em;color:var(--ink)}
footer{padding:8px 20px 18px;color:var(--muted);font-size:11.5px}
"""

_JS = r"""
const D = JSON.parse(document.getElementById('cocross-data').textContent);
const T = D.theme;
const hex = h => [1,3,5].map(i => parseInt(h.slice(i, i + 2), 16));
const mixc = (a, b, t) => { const x = hex(a), y = hex(b);
  return 'rgb(' + x.map((v, i) => Math.round(v + (y[i] - v) * t)).join(',') + ')'; };
function ramp(stops, t) { t = Math.max(0, Math.min(1, t)); const k = (stops.length - 1) * t;
  const i = Math.min(Math.floor(k), stops.length - 2); return mixc(stops[i], stops[i + 1], k - i); }
function colour(w, wmax, signed, shade = 1) { const t = shade * (0.18 + 0.82 * Math.min(1, Math.abs(w) / (wmax || 1)));
  if (signed) return w < 0 ? mixc(T.mid, T.neg, t) : mixc(T.mid, T.pos, t); return ramp(T.seq, t); }
const NS = 'http://www.w3.org/2000/svg';
function el(tag, attrs, parent) { const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const tip = document.getElementById('tip');
function showTip(ev, html) { tip.innerHTML = html; tip.style.display = 'block';
  tip.style.left = Math.min(ev.clientX + 14, window.innerWidth - 330) + 'px'; tip.style.top = (ev.clientY + 12) + 'px'; }
function hideTip() { tip.style.display = 'none'; }
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const fmt = x => (x === null || x === undefined || !isFinite(x)) ? 'n/a' : (Math.abs(x) >= 1000 ? Math.round(x).toLocaleString('en-GB')
  : (+(+x).toPrecision(3)).toString());
const short = (s, n) => { s = String(s); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
// ------------------------------------------------------------------ state
const SI = {}; D.sets.forEach((s, i) => SI[s.name] = i);
const active = new Set(D.sets.map(s => s.name));
const ident = () => D.sets.map(s => Array.from({length: s.m}, (_, i) => i));
let order = ident(), pos = ident();
const pins = D.sets.map(() => []);
let hoverKey = null, sticky = null, zoom = 1;
const key = (si, e) => si + ':' + e;
const unkey = k => k.split(':').map(Number);
function setPos(si) { const p = new Array(order[si].length); order[si].forEach((e, i) => p[e] = i); pos[si] = p; }
const isModel = () => order.every(o => o.every((e, i) => e === i));
const degree = D.sets.map(s => new Float64Array(s.m)), nlinks = D.sets.map(s => new Int32Array(s.m));
for (const r of D.relations) { const a = SI[r.source], b = SI[r.target];
  for (const [i, j, w] of r.links) { degree[a][i] += Math.abs(w); nlinks[a][i]++; if (!(r.oneMode && i === j)) { degree[b][j] += Math.abs(w); nlinks[b][j]++; } } }
// ---------------------------------------------------- crossings in the browser
function relCrossings(r) {
  const ps = pos[SI[r.source]], pt = pos[SI[r.target]], nt = pt.length;
  const L = r.links.map(([i, j, w]) => { let c = pt[j]; if (r.signed && w < 0) c = nt - 1 - c; return [ps[i], c, Math.abs(w)]; });
  L.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const tree = new Float64Array(nt + 1); let tot = 0, totalW = 0;
  const add = (c, w) => { for (let k = c + 1; k <= nt; k += k & -k) tree[k] += w; };
  const upto = c => { let s = 0; for (let k = c + 1; k > 0; k -= k & -k) s += tree[k]; return s; };
  for (let g = 0; g < L.length;) { let h = g; while (h < L.length && L[h][0] === L[g][0]) h++;
    for (let q = g; q < h; q++) tot += L[q][2] * (totalW - upto(L[q][1]));
    for (let q = g; q < h; q++) { add(L[q][1], L[q][2]); totalW += L[q][2]; }
    g = h; }
  return tot;
}
const nowCrossings = () => D.relations.map(r => (r.complete ? relCrossings(r) : r.crossings));
// ------------------------------------------------- barycentre sweep with pins
function sweep(maxIt = 40) {
  const x = D.sets.map((s, si) => pos[si].map(p => s.m > 1 ? p / (s.m - 1) : 0.5));
  for (let it = 0; it < maxIt; it++) {
    let moved = false;
    D.sets.forEach((s, si) => {
      const n = s.m, num = new Float64Array(n), den = new Float64Array(n);
      for (const r of D.relations) { const st = r.strength; if (!(st > 0)) continue;
        const a = SI[r.source], b = SI[r.target];
        if (a === si) for (const [i, j, w] of r.links) { const xp = x[b][j]; const v = (r.signed && w < 0) ? 1 - xp : xp;
          const q = Math.abs(w) * st; num[i] += q * v; den[i] += q; }
        if (b === si) for (const [i, j, w] of r.links) { const xp = x[a][i]; const v = (r.signed && w < 0) ? 1 - xp : xp;
          const q = Math.abs(w) * st; num[j] += q * v; den[j] += q; } }
      const cur = order[si], p = pos[si], pin = new Set(pins[si]);
      const k = e => den[e] > 0 ? num[e] / den[e] : x[si][e];
      const rest = cur.filter(e => !pin.has(e)).sort((u, v) => (k(u) - k(v)) || (p[u] - p[v]));
      const next = pins[si].concat(rest);
      if (next.some((e, i) => e !== cur[i])) moved = true;
      order[si] = next; setPos(si);
      x[si] = pos[si].map(q => n > 1 ? q / (n - 1) : 0.5);
    });
    if (!moved) break;
  }
}
// ------------------------------------------------------------ registry
let reg = new Map(), partners = new Map(), labs = new Map();
const push = (m, k, v) => { if (!m.has(k)) m.set(k, []); m.get(k).push(v); };
function addPartner(a, b) { if (!partners.has(a)) partners.set(a, new Set()); partners.get(a).add(b); }
function elementTip(k) { const [si, e] = unkey(k); const s = D.sets[si];
  const w = s.weights ? `<br>element weight ${fmt(s.weights[e])}` : '';
  const pinned = pins[si].includes(e) ? '<br><b>pinned to the front</b>' : '';
  const act = D.canPin && document.getElementById('reorder').checked ? (pins[si].includes(e) ? 'click to unpin' : 'click to pin it to the front and re-order')
    : 'click to keep its links highlighted';
  return `<b>${esc(s.labels[e])}</b><br>${esc(s.name)}, position ${pos[si][e] + 1} of ${s.m}` +
    `<br>${nlinks[si][e]} link${nlinks[si][e] === 1 ? '' : 's'}, total weight ${fmt(degree[si][e])}${w}${pinned}<br><i>${act}</i>`; }
function linkTip(r, i, j, w) { const a = D.sets[SI[r.source]], b = D.sets[SI[r.target]];
  return `<b>${esc(r.name)}</b><br>${esc(a.labels[i])} (${esc(a.name)})<br>→ ${esc(b.labels[j])} (${esc(b.name)})<br>weight ${fmt(w)}`; }
function bindElement(node, k) {
  node.addEventListener('mouseenter', ev => { hoverKey = k; highlight(); showTip(ev, elementTip(k)); });
  node.addEventListener('mousemove', ev => showTip(ev, elementTip(k)));
  node.addEventListener('mouseleave', () => { hoverKey = null; highlight(); hideTip(); });
  node.addEventListener('click', () => clickElement(k)); }
function bindLink(node, r, i, j, w) {
  const ka = key(SI[r.source], i);
  node.addEventListener('mousemove', ev => showTip(ev, linkTip(r, i, j, w)));
  node.addEventListener('mouseleave', hideTip);
  node.addEventListener('click', () => { sticky = sticky === ka ? null : ka; highlight(); }); }
function highlight() {
  const k = hoverKey || sticky;
  for (const e of document.querySelectorAll('.hl, .self')) e.classList.remove('hl', 'self');
  const views = document.querySelectorAll('svg.view');
  if (!k) { views.forEach(v => v.classList.remove('focus')); return; }
  views.forEach(v => v.classList.add('focus'));
  for (const e of reg.get(k) || []) e.classList.add('hl');
  for (const q of partners.get(k) || []) for (const e of labs.get(q) || []) e.classList.add('hl');
  for (const e of labs.get(k) || []) e.classList.add('self');
}
// ------------------------------------------------------------- the tables
const mirror = document.getElementById('mirror');
function renderTables() {
  const holder = document.getElementById('wrap'); holder.innerHTML = '';
  const S = D.sets.filter(s => active.has(s.name));
  const off = {}; let N = 0; for (const s of S) { off[s.name] = N; N += s.m; }
  if (!N) { holder.textContent = 'Select at least one set.'; return; }
  const cs = Math.max(1, Math.min(18, N > 250 ? 640 / N : Math.floor(640 / N)));
  const showLab = cs >= 8; const fs = Math.min(11, cs - 1.5);
  const maxLen = Math.max(...S.flatMap(s => s.labels.map(l => Math.min(String(l).length, 22))));
  const mL = showLab ? Math.min(170, 12 + maxLen * fs * 0.58) : 12, mT = mL;
  const W = mL + N * cs + 40, H = mT + N * cs + 40;
  const svg = el('svg', {width: W * zoom, height: H * zoom, viewBox: `0 0 ${W} ${H}`, role: 'img', class: 'view', id: 'tables'}, holder);
  el('title', {}, svg).textContent = 'Every relation in its block, every set in its current order';
  const g = el('g', {transform: `translate(${mL},${mT})`}, svg);
  const owned = new Set(); for (const r of D.relations) { owned.add(r.source + '|' + r.target);
    if (r.oneMode) owned.add(r.target + '|' + r.source); }
  for (const a of S) for (const b of S) {
    const has = owned.has(a.name + '|' + b.name) || (mirror.checked && owned.has(b.name + '|' + a.name));
    el('rect', {x: off[b.name] * cs, y: off[a.name] * cs, width: b.m * cs, height: a.m * cs, fill: has ? '#fff' : T.paper, class: 'deco'}, g); }
  for (const r of D.relations) {
    if (!active.has(r.source) || !active.has(r.target)) continue;
    const sa = SI[r.source], sb = SI[r.target];
    const views = [[r.source, r.target, false]];
    if (!r.oneMode && mirror.checked && !owned.has(r.target + '|' + r.source)) views.push([r.target, r.source, true]);
    for (const [a, b, light] of views) {
      const lg = el('g', {}, g);
      for (const [i, j, w] of r.links) {
        const ia = light ? j : i, jb = light ? i : j, A = light ? sb : sa, B = light ? sa : sb;
        const rc = el('rect', {x: (off[b] + pos[B][jb]) * cs, y: (off[a] + pos[A][ia]) * cs, width: cs, height: cs,
          fill: colour(w, r.wmax, r.signed, (light ? 0.4 : 1) * (r.binary && !r.signed ? 0.72 : 1)), class: 'lk'}, lg);
        push(reg, key(sa, i), rc); push(reg, key(sb, j), rc); addPartner(key(sa, i), key(sb, j)); addPartner(key(sb, j), key(sa, i));
        bindLink(rc, r, i, j, w);
      }
    }
  }
  if (isModel()) for (const a of S) for (const b of S) {   // cell outlines only for the model orders
    if (!(owned.has(a.name + '|' + b.name) || owned.has(b.name + '|' + a.name))) continue;
    const ca = a.cells, cb = b.cells; if (!ca && !cb) continue;
    if (ca) for (let k = 1; k < a.m; k++) if (ca[k] !== ca[k - 1]) el('line', {x1: off[b.name] * cs,
      x2: (off[b.name] + b.m) * cs, y1: (off[a.name] + k) * cs, y2: (off[a.name] + k) * cs, stroke: T.accent,
      'stroke-width': 0.8, opacity: 0.7, class: 'deco'}, g);
    if (cb) for (let k = 1; k < b.m; k++) if (cb[k] !== cb[k - 1]) el('line', {y1: off[a.name] * cs,
      y2: (off[a.name] + a.m) * cs, x1: (off[b.name] + k) * cs, x2: (off[b.name] + k) * cs, stroke: T.accent,
      'stroke-width': 0.8, opacity: 0.7, class: 'deco'}, g);
    if (ca && cb) { const runs = c => { const o = []; let s = 0; for (let k = 1; k <= c.length; k++)
        if (k === c.length || c[k] !== c[s]) { o.push([s, k, c[s]]); s = k; } return o; };
      const rb = runs(cb); for (const [s0, s1, id] of runs(ca)) { if (id < 0) continue;
        for (const [t0, t1, id2] of rb) if (id2 === id) el('rect', {x: (off[b.name] + t0) * cs,
          y: (off[a.name] + s0) * cs, width: (t1 - t0) * cs, height: (s1 - s0) * cs, fill: 'none',
          stroke: T.accent, 'stroke-width': 1.8, class: 'deco'}, g); } }
  }
  for (const s of S.slice(1)) { el('line', {x1: off[s.name] * cs, x2: off[s.name] * cs, y1: 0, y2: N * cs,
    stroke: T.ink, 'stroke-width': 1.2, class: 'deco'}, g); el('line', {y1: off[s.name] * cs, y2: off[s.name] * cs, x1: 0,
    x2: N * cs, stroke: T.ink, 'stroke-width': 1.2, class: 'deco'}, g); }
  el('rect', {x: 0, y: 0, width: N * cs, height: N * cs, fill: 'none', stroke: T.ink, 'stroke-width': 1.2, class: 'deco'}, g);
  for (const r of D.relations) { if (r.role === 'core' || !active.has(r.source) || !active.has(r.target)) continue;
    for (const [a, b] of [[r.source, r.target], [r.target, r.source]]) el('rect', {x: off[b] * cs, y: off[a] * cs,
      width: D.sets[SI[b]].m * cs, height: D.sets[SI[a]].m * cs, fill: 'none', stroke: T.brand, 'stroke-width': 1.5,
      'stroke-dasharray': r.role === 'context' ? '6 3' : '1.5 3', class: 'deco'}, g); }
  for (const s of S) {
    const si = SI[s.name];
    for (let e = 0; e < s.m; e++) {
      const k = key(si, e), p = pos[si][e], pinned = pins[si].includes(e);
      const items = [];
      if (showLab) {
        const t1 = el('text', {x: -4, y: (off[s.name] + p + 0.5) * cs, 'text-anchor': 'end', 'dominant-baseline': 'middle',
          class: 'lab' + (pinned ? ' pin' : ''), 'font-size': fs}, g); t1.textContent = short(s.labels[e], 22);
        const t2 = el('text', {transform: `translate(${(off[s.name] + p + 0.5) * cs},-4) rotate(-90)`, 'dominant-baseline': 'middle',
          class: 'lab' + (pinned ? ' pin' : ''), 'font-size': fs}, g); t2.textContent = short(s.labels[e], 22);
        items.push(t1, t2);
      } else {
        items.push(el('rect', {x: -10, y: (off[s.name] + p) * cs, width: 9, height: cs, fill: pinned ? T.brand : T.grid, class: 'lab'}, g));
        items.push(el('rect', {y: -10, x: (off[s.name] + p) * cs, height: 9, width: cs, fill: pinned ? T.brand : T.grid, class: 'lab'}, g));
      }
      for (const it of items) { bindElement(it, k); push(labs, k, it); }
    }
    const c = (off[s.name] + s.m / 2) * cs;
    el('text', {x: c, y: N * cs + 16, 'text-anchor': 'middle', class: 'setname'}, g).textContent = `${s.name} (${s.n})`;
    el('text', {transform: `translate(${N * cs + 16},${c}) rotate(90)`, 'text-anchor': 'middle', class: 'setname'}, g).textContent = `${s.name} (${s.n})`;
  }
}
// ------------------------------------------------------------- the layers
function renderLayers() {
  const holder = document.getElementById('layers'); holder.innerHTML = '';
  const L = D.layers.filter(s => active.has(s));
  if (!L.length) { holder.textContent = 'No linked set selected.'; return; }
  const sizes = L.map(s => D.sets[SI[s]].m), maxN = Math.max(...sizes);
  const rowH = Math.max(2, Math.min(16, 620 / maxN)); const showLab = rowH >= 8; const fs = Math.min(11, rowH - 1.5);
  const lens = L.map(s => Math.max(...D.sets[SI[s]].labels.map(l => Math.min(String(l).length, 18))));
  const head = s => (String(s).length + 6) * 12 * 0.62 / 2 + 4;
  const labL = Math.max(showLab ? 10 + lens[0] * fs * 0.58 : 10, head(L[0])),
    labR = Math.max(showLab ? 10 + lens[L.length - 1] * fs * 0.58 : 10, head(L[L.length - 1]), 70);
  const nl = D.relations.reduce((a, r) => a + r.links.length, 0), fade = Math.min(1, Math.sqrt(800 / Math.max(nl, 1)));
  const gap = L.length > 1 ? Math.max(130, Math.min(230, 760 / (L.length - 1))) : 120;
  const top = 64, span = maxN * rowH;
  const W = labL + labR + gap * Math.max(L.length - 1, 0) + 30 + (L.length === 1 ? 80 : 0), H = top + span + 24;
  const svg = el('svg', {width: W * zoom, height: H * zoom, viewBox: `0 0 ${W} ${H}`, role: 'img', class: 'view', id: 'layerview'}, holder);
  el('title', {}, svg).textContent = 'Every set as a layer in its current order';
  const X = li => labL + 10 + li * gap;
  const Y = (si, e) => top + (pos[si][e] + 0.5) * span / D.sets[si].m;
  const g = el('g', {}, svg);
  const crossTxt = [];
  for (let li = 0; li + 1 < L.length; li++) {
    const a = L[li], b = L[li + 1];
    const rels = D.relations.filter(r => !r.oneMode && ((r.source === a && r.target === b) || (r.source === b && r.target === a)));
    rels.forEach((r, ri) => {
      const flip = r.source !== a; const sa = SI[r.source], sb = SI[r.target];
      const base = rels.length > 1 ? T.cat[ri % T.cat.length] : T.pos;
      const lg = el('g', {}, g);
      for (const [i, j, w] of r.links) {
        const t = Math.min(1, Math.abs(w) / (r.wmax || 1));
        const x1 = X(flip ? li + 1 : li), x2 = X(flip ? li : li + 1);
        const ln = el('line', {x1, x2, y1: Y(sa, i), y2: Y(sb, j), stroke: w < 0 ? T.neg : base,
          'stroke-opacity': (fade * (0.25 + 0.6 * t)).toFixed(3), 'stroke-width': (0.6 + 1.6 * t).toFixed(2), class: 'ln',
          'stroke-dasharray': w < 0 ? '4 3' : 'none'}, lg);
        push(reg, key(sa, i), ln); push(reg, key(sb, j), ln); addPartner(key(sa, i), key(sb, j)); addPartner(key(sb, j), key(sa, i));
        bindLink(ln, r, i, j, w);
      }
      crossTxt.push([li, ri, r]);
    });
  }
  L.forEach((s, li) => {   // one-mode relations as arcs beside the layer
    for (const r of D.relations.filter(r => r.oneMode && r.source === s)) {
      const si = SI[s], side = (li === L.length - 1 && L.length > 1) ? -1 : 1, lg = el('g', {}, g);
      const seen = new Set(r.links.map(([i, j]) => i + ',' + j));
      for (const [i, j, w] of r.links) { if (i === j || (i > j && seen.has(j + ',' + i))) continue;
        const y1 = Y(si, i), y2 = Y(si, j), d = side * Math.min(gap * 0.42, 6 + Math.abs(y2 - y1) * 0.5), x = X(li);
        const t = Math.min(1, Math.abs(w) / (r.wmax || 1));
        const pth = el('path', {d: `M${x},${y1} C${x + d},${y1} ${x + d},${y2} ${x},${y2}`, fill: 'none',
          stroke: w < 0 ? T.neg : T.cat[2], 'stroke-opacity': (0.3 + 0.6 * t).toFixed(2), 'stroke-width': (0.6 + 1.2 * t).toFixed(2),
          class: 'ln', 'stroke-dasharray': w < 0 ? '4 3' : 'none'}, lg);
        push(reg, key(si, i), pth); push(reg, key(si, j), pth); addPartner(key(si, i), key(si, j)); addPartner(key(si, j), key(si, i));
        bindLink(pth, r, i, j, w);
      }
      crossTxt.push([li, -1, r]);
    }
  });
  L.forEach((s, li) => {
    const si = SI[s], set = D.sets[si], x = X(li);
    el('line', {x1: x, x2: x, y1: top - 4, y2: top + span + 4, stroke: T.grid, 'stroke-width': 1, class: 'deco'}, g);
    const wmax = set.weights ? Math.max(...set.weights.map(Math.abs)) || 1 : 0;
    for (let e = 0; e < set.m; e++) {
      const k = key(si, e), y = Y(si, e), pinned = pins[si].includes(e);
      const rad = Math.max(1.5, Math.min(5.5, rowH * 0.32)) * (set.weights ? 0.6 + 0.8 * Math.sqrt(Math.abs(set.weights[e]) / wmax) : 1);
      const nd = el('circle', {cx: x, cy: y, r: rad.toFixed(2), fill: set.cells && isModel() && set.cells[e] >= 0 ? T.cat[set.cells[e] % T.cat.length] : T.ink,
        class: 'node lab' + (pinned ? ' pin' : '')}, g);
      bindElement(nd, k); push(labs, k, nd);
      if (showLab) {
        const first = li === 0, last = li === L.length - 1 && L.length > 1;
        const tx = first ? x - rad - 4 : (last ? x + rad + 4 : x);
        const t = el('text', {x: tx, y, 'text-anchor': first ? 'end' : (last ? 'start' : 'middle'), 'dominant-baseline': 'middle',
          class: 'lab' + (pinned ? ' pin' : ''), 'font-size': fs,
          style: (!first && !last) ? 'paint-order:stroke;stroke:#fff;stroke-width:3px' : ''}, g);
        t.textContent = short(set.labels[e], 18); bindElement(t, k); push(labs, k, t);
      }
    }
    el('text', {x, y: top - 12, 'text-anchor': 'middle', class: 'setname'}, g).textContent = `${s} (${set.n})`;
  });
  const now = nowCrossings();
  const byGap = {};
  for (const [li, ri, r] of crossTxt) { const idx = D.relations.indexOf(r);
    const txt = `${short(r.name, 20)}: ${fmt(now[idx])}`; (byGap[li + (ri < 0 ? 0 : 0.5)] = byGap[li + (ri < 0 ? 0 : 0.5)] || []).push(txt); }
  for (const p in byGap) { const xx = L.length === 1 ? X(0) : labL + 10 + (+p) * gap, onLayer = Number.isInteger(+p);
    const anchor = onLayer && +p === L.length - 1 && L.length > 1 ? 'end' : (onLayer && +p === 0 ? 'start' : 'middle');
    byGap[p].forEach((txt, q) => el('text', {x: anchor === 'end' ? xx + labR - 6 : (anchor === 'start' ? xx - labL : xx),
      y: (onLayer ? 28 : 14) + q * 12, 'text-anchor': anchor, fill: onLayer ? T.cat[2] : T.muted, 'font-size': 10.5}, g).textContent = txt + ' crossings'); }
}
// ------------------------------------------------------------- interaction
function renderAll() { reg = new Map(); partners = new Map(); labs = new Map(); renderTables(); renderLayers(); table(); highlight();
  document.getElementById('reset').disabled = !pins.some(p => p.length) && isModel(); }
function status(h) { document.getElementById('status').innerHTML = h; }
const total = arr => arr.reduce((a, b) => a + (isFinite(b) ? b : 0), 0);
function clickElement(k) {
  const [si, e] = unkey(k);
  if (D.canPin && document.getElementById('reorder').checked) {
    const before = total(nowCrossings());
    const p = pins[si], at = p.indexOf(e);
    if (at >= 0) p.splice(at, 1); else p.push(e);
    sweep(); hoverKey = null; renderAll();
    const after = total(nowCrossings());
    const names = pins.flatMap((q, s) => q.map(x => `<b>${esc(D.sets[s].labels[x])}</b>`));
    status(names.length ? `Pinned to the front: ${names.join(', ')}. The other elements followed by a barycentre sweep; ` +
      `crossings ${fmt(before)} → ${fmt(after)} (model orders: ${fmt(total(D.relations.map(r => r.crossings)))}).`
      : `No pins left; crossings now ${fmt(after)}. Press “reset orders” to return to the model orders.`);
  } else {
    sticky = sticky === k ? null : k; highlight();
    status(sticky ? `Highlighted: <b>${esc(D.sets[si].labels[e])}</b> (${esc(D.sets[si].name)}) with ${nlinks[si][e]} links. Click again or press Esc to clear.` : '');
  }
}
function table() {
  const tb = document.querySelector('#xt tbody'); tb.innerHTML = '';
  const now = nowCrossings();
  D.relations.forEach((r, i) => {
    const tr = document.createElement('tr'); const q = r.expected > 0 ? now[i] / r.expected : 0;
    const w = isFinite(q) ? Math.round(70 * Math.min(q, 1.4) / 1.4) : 0;
    const cls = now[i] < r.crossings - 1e-9 ? 'better' : (now[i] > r.crossings + 1e-9 ? 'worse' : '');
    tr.innerHTML = `<td>${esc(r.name)}</td><td>${esc(r.source)} × ${esc(r.target)}</td><td>${esc(r.role)}</td>` +
      `<td class="num">${r.nnz.toLocaleString('en-GB')}</td><td class="num">${fmt(r.crossings)}</td>` +
      `<td class="num ${cls}">${r.complete ? fmt(now[i]) : 'n/a'}</td>` +
      `<td class="num">${fmt(q)} <span class="rbar" style="width:${w}px;background:${ramp([T.pos, '#A9B1BA', T.neg], Math.min(1, q))}"></span></td>`;
    tb.appendChild(tr);
  });
}
function selector() {
  const box = document.getElementById('sets');
  for (const s of D.sets) { const l = document.createElement('label'); const c = document.createElement('input');
    c.type = 'checkbox'; c.checked = true; c.addEventListener('change', () => { c.checked ? active.add(s.name)
      : active.delete(s.name); renderAll(); }); l.appendChild(c); l.append(' ' + s.name + ' (' + s.n + ')'); box.appendChild(l); }
}
document.getElementById('zoom').addEventListener('input', ev => { zoom = +ev.target.value; renderAll(); });
mirror.addEventListener('change', renderAll);
document.getElementById('clear').addEventListener('click', () => { sticky = null; hoverKey = null; highlight(); status(''); });
document.getElementById('reset').addEventListener('click', () => { order = ident(); pos = ident(); pins.forEach(p => p.length = 0);
  sticky = null; renderAll(); status('Back to the model orders.'); });
document.addEventListener('keydown', ev => { if (ev.key === 'Escape') { sticky = null; hoverKey = null; highlight(); status(''); } });
document.getElementById('find').addEventListener('change', ev => { const q = ev.target.value.trim().toLowerCase();
  if (!q) return; for (const s of D.sets) { if (!active.has(s.name)) continue; const k = s.labels.findIndex(l =>
    String(l).toLowerCase().includes(q)); if (k >= 0) { sticky = key(SI[s.name], k); highlight();
      status(`Found <b>${esc(s.labels[k])}</b> (${esc(s.name)}).`); return; } }
  status('No label contains “' + esc(q) + '”.'); });
if (!D.canPin) { const rb = document.getElementById('reorder'); rb.checked = false; rb.disabled = true;
  document.getElementById('reorderlab').title = 'Re-ordering in the page needs unbinned data with at most 2000 elements.'; }
const lg = document.getElementById('legend');
lg.innerHTML = `<span>weight</span><span class="sw" style="background:linear-gradient(90deg,${T.seq.join(',')})"></span>` +
  (D.relations.some(r => r.signed) ? `<span>signed</span><span class="sw" style="background:linear-gradient(90deg,` +
  `${T.neg},${T.mid},${T.pos})"></span><span>negative – positive</span>` : '');
window.cocross = {D, sweep, relCrossings, nowCrossings, clickElement, order: () => order, pins};
selector(); renderAll();
"""


def to_html(
    model: Any,
    path: str | Path,
    cells: Any = None,
    title: str | None = None,
    *,
    sets: Sequence[str] | None = None,
    max_elements: int = 600,
    max_links: int = 60000,
    theme: Any = None,
) -> str:
    """Write a self-contained interactive HTML page of a co-ordered schema.

    The page has two linked views.  The tables view is the mosaic: every set
    on both axes in its order, every relation in its block.  The layers view
    draws every set as a vertical list (the multipartite drawing) with the
    links between neighbouring layers and one-mode relations as arcs.
    Hovering over an element highlights its links and partners in both views;
    tooltips give labels, positions, link counts and weights.  Clicking an
    element pins it to the front of its set and re-runs a barycentre sweep in
    the browser for all other elements (pinned elements keep the front
    positions in the order they were clicked), so the reader can impose a
    goal and see how the rest of the schema follows; the table of crossings
    shows the model value and the current value after every pin, and "reset
    orders" returns to the model.  Re-ordering is offered for unbinned
    schemas of at most 2000 elements; otherwise a click keeps the
    highlighting.  Nothing is loaded from the network.

    Parameters
    ----------
    model : CoCross or (Schema, dict) or Schema
        Fitted model or schema with orders.
    path : str or Path
        File to write (``.html``).
    cells : Cells or dict, optional
        Cells outlined in every block (shown for the model orders).
    title : str, optional
        Page title.
    sets : sequence of str, optional
        Sets to include and their order; default all.
    max_elements : int, default 600
        Above this many elements in total, elements are merged into bins
        (labels then name the first and last element of a bin).
    max_links : int, default 60000
        Keep at most about this many links (the heaviest per relation).
    theme : {"default", "pe"} or Theme, optional
        Colour theme.

    Returns
    -------
    str
        The path of the written file.

    Examples
    --------
    >>> to_html(model, "mosaic.html")  # doctest: +SKIP
    'mosaic.html'
    """
    data = _payload(model, cells, sets, max_elements, max_links, theme)
    th = get_theme(theme)
    css = _CSS % {"ink": th.ink, "muted": th.muted, "brand": th.brand, "accent": th.accent, "paper": th.paper,
                  "grid": th.grid, "neg": th.neg}
    n_sets, n_rel = len(data["sets"]), len(data["relations"])
    ttl = title if title is not None else f"Co-ordered schema: {n_sets} sets, {n_rel} relations"
    sub = (f"Schema shape: {data['kind']}. Tables: every set on both axes in its order, each relation in its "
           "block (pale blocks repeat a relation transposed). Layers: every set as a list, links between neighbours.")
    notes = []
    if data["binned"]:
        notes.append(f"More than {max_elements} elements: neighbouring elements are merged into bins.")
    if data["dropped"]:
        notes.append(f"{data['dropped']:,} of the weakest links are not drawn (their relations show no current "
                     "crossings).")
    blob = json.dumps(_finite(data), separators=(",", ":"))
    blob = blob.replace("</", "<\\/")
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="cocross">
<title>{_html.escape(ttl)}</title>
<style>{css}</style>
</head>
<body>
<header><h1>{_html.escape(ttl)}</h1><div class="sub">{_html.escape(sub)}</div></header>
<div class="bar">
<span><b>Sets:</b> <span id="sets"></span></span>
<label><input type="checkbox" id="mirror" checked> transposed copies</label>
<label id="reorderlab"><input type="checkbox" id="reorder" checked> click pins to the front and re-orders</label>
<button id="reset" type="button">reset orders</button>
<label>zoom <input type="range" id="zoom" min="0.5" max="3" step="0.1" value="1"></label>
<input type="search" id="find" placeholder="find a label, press Enter">
<button id="clear" type="button">clear highlight</button>
</div>
<main>
<div class="panel"><h3>Tables</h3><div id="wrap" class="scroll"></div></div>
<div class="panel"><h3>Layers</h3><div id="layers" class="scroll"></div></div>
<div id="info">
<div id="status" class="note">Hover over an element for its links in both views; click an element to pin it to the
front of its set (the other elements follow), or a link to keep its row element highlighted.</div>
<div class="legend" id="legend"></div>
<h3>Crossings per relation</h3>
<table id="xt"><thead><tr><th>relation</th><th>rows × columns</th><th>role</th><th>links</th>
<th>crossings (model)</th><th>crossings (now)</th><th>ratio (now)</th></tr></thead><tbody></tbody></table>
<p class="note">The crossing ratio is the number of crossings over its expected value for random orders:
near 0 means clean blocks, near 1 no more structure than chance.</p>
{''.join(f'<p class="note">{_html.escape(x)}</p>' for x in notes)}
</div>
</main>
<footer>Made with cocross. Self-contained page: no data leaves this file.</footer>
<div id="tip"></div>
<script type="application/json" id="cocross-data">{blob}</script>
<script>{_JS}</script>
</body>
</html>
"""
    p = Path(path)
    p.write_text(page, encoding="utf-8")
    return str(p)


def _finite(obj: Any) -> Any:
    """Replace NaN and infinities by None so the JSON is strict."""
    if isinstance(obj, float):
        return obj if np.isfinite(obj) else None
    if isinstance(obj, dict):
        return {k: _finite(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_finite(v) for v in obj]
    return obj
