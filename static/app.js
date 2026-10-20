'use strict';

const state = { config: null, estimate: null, wardrobe: [], editingId: null, counter: 1, svgCount: 0 };
const $ = (id) => document.getElementById(id);
const nice = (s) => String(s).replace(/_/g, ' ');
const SVG_NS = 'http://www.w3.org/2000/svg';

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === false || v == null) continue;
    if (k === 'text') el.textContent = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false) continue;
    el.append(kid.nodeType ? kid : document.createTextNode(kid));
  }
  return el;
}

function s(tag, attrs, ...kids) {
  const el = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs || {})) el.setAttribute(k, v);
  for (const kid of kids.flat(Infinity)) if (kid != null) el.append(kid.nodeType ? kid : document.createTextNode(kid));
  return el;
}

async function getJson(url, options) {
  const res = await fetch(url, options);
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(typeof body.detail === 'string' ? body.detail : res.statusText);
    err.body = body;
    throw err;
  }
  return body;
}

/* ---------- start-up ---------- */

async function init() {
  state.config = await getJson('/api/config');
  const sample = await getJson('/api/wardrobe/sample');
  state.wardrobe = sample.items.map((i) => ({ ...i }));
  state.sampleDisclosure = sample.disclosure;
  state.sampleItems = sample.items;

  const n = state.config.notices;
  $('banner').textContent = `${n.prototype} ${n.sample}`;
  $('sample-banner').textContent = n.sample;
  $('estimate-note').textContent = n.estimate;
  $('disclaimer').textContent = n.disclaimer;

  for (const [key, label] of Object.entries(state.config.objectives)) $('objective').append(h('option', { value: key, text: label }));
  for (const o of state.config.occasions) $('occasion').append(h('option', { value: o, text: o === 'any' ? 'Any occasion' : nice(o) }));
  $('objective').addEventListener('change', showObjectiveNote);
  showObjectiveNote();

  buildItemForm();
  renderWardrobe();

  $('consent').addEventListener('change', (e) => {
    $('photo').disabled = !e.target.checked;
    $('skip').disabled = !e.target.checked;
  });
  $('photo').addEventListener('change', onPhoto);
  $('skip').addEventListener('click', () => { state.estimate = null; showObservations(null); setStatus('No photo used. Please select your observations.'); });
  $('reset-sample').addEventListener('click', () => { state.wardrobe = state.sampleItems.map((i) => ({ ...i })); renderWardrobe(); });
  $('clear-wardrobe').addEventListener('click', () => { state.wardrobe = []; renderWardrobe(); });
  $('go').addEventListener('click', onRecommend);
}

function showObjectiveNote() {
  $('objective-note').textContent = state.config.objective_notes[$('objective').value] || '';
}

function setStatus(text) { $('photo-status').textContent = text; }

/* ---------- photo ---------- */

async function downscale(file, maxDim = 1024) {
  const bitmap = await createImageBitmap(file);
  const scale = Math.min(1, maxDim / Math.max(bitmap.width, bitmap.height));
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(bitmap.width * scale);
  canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  bitmap.close();
  return new Promise((resolve) => canvas.toBlob(resolve, 'image/jpeg', 0.85));
}

async function onPhoto(e) {
  const file = e.target.files[0];
  if (!file) return;
  $('failures').replaceChildren();
  setStatus('Analysing photo...');
  try {
    const blob = await downscale(file);
    const data = await getJson('/api/analyze', { method: 'POST', headers: { 'Content-Type': 'image/jpeg' }, body: blob });
    if (!data.valid) {
      setStatus('This photo could not be used. You can try another photo or skip the photo.');
      $('failures').replaceChildren(...data.failures.map((f) => h('li', { text: f.message })));
      return;
    }
    state.estimate = data.estimate;
    setStatus(data.photo_status);
    showObservations(data.estimate);
  } catch (err) {
    setStatus(`Analysis failed: ${err.message}`);
  } finally {
    e.target.value = ''; // forget the selected file
  }
}

/* ---------- observations ---------- */

function showObservations(estimate) {
  for (const id of ['step-observations', 'step-wardrobe', 'step-choose']) $(id).hidden = false;
  const form = $('obs-form');
  form.replaceChildren();
  for (const [key, spec] of Object.entries(state.config.observations)) {
    const est = estimate && estimate[key] ? estimate[key] : null;
    const select = h('select', { id: `obs-${key}` },
      h('option', { value: '', text: 'Not sure / not provided' }),
      spec.values.map((v) => h('option', { value: v, text: nice(v) })));
    if (est) select.value = est.value;
    const tag = est
      ? h('span', { class: 'tag', text: est.near_boundary ? 'estimated, close to a boundary' : 'estimated' })
      : h('span', { class: 'tag warn', text: key === 'waist_pos' ? 'your selection' : 'your entry' });
    const hint = key === 'waist_pos' ? h('span', { class: 'note', text: 'The pose model has no waist point, so please select this yourself.' })
      : key === 'shoulder_hip' ? h('span', { class: 'note', text: 'Shown for information; no enabled rule uses it yet.' }) : null;
    form.append(h('label', {}, h('span', {}, spec.label, tag), select, hint));
  }
  if (estimate) {
    $('quality').textContent = `Landmark quality: ${estimate.landmark_quality}. ${estimate.labels.quality}`;
    $('technical-pre').textContent = JSON.stringify(estimate.technical_detail, null, 2);
    $('technical').hidden = false;
  } else {
    $('quality').textContent = '';
    $('technical').hidden = true;
  }
}

function readObservations() {
  const out = {};
  for (const key of Object.keys(state.config.observations)) out[key] = $(`obs-${key}`).value || null;
  return out;
}

/* ---------- wardrobe ---------- */

const ITEM_ATTRS = ['length', 'sleeve', 'neckline', 'waist_placement', 'rise', 'waist_detail', 'pattern'];

function renderWardrobe() {
  const body = $('wardrobe-table').querySelector('tbody');
  body.replaceChildren(...state.wardrobe.map((item) => h('tr', {},
    h('td', { text: item.name }),
    h('td', { text: item.category }),
    h('td', { text: ITEM_ATTRS.filter((a) => item[a]).map((a) => `${nice(a)}: ${nice(item[a])}`).join('; ') }),
    h('td', { text: item.occasions.join(', ') }),
    h('td', {},
      h('button', { type: 'button', text: 'Edit', onclick: () => editItem(item.id) }), ' ',
      h('button', { type: 'button', text: 'Delete', onclick: () => { state.wardrobe = state.wardrobe.filter((i) => i.id !== item.id); renderWardrobe(); } })))));
}

function optionList(values, blankLabel) {
  return [h('option', { value: '', text: blankLabel }), ...values.map((v) => h('option', { value: v, text: nice(v) }))];
}

function buildItemForm() {
  const v = state.config.vocabulary;
  const form = $('item-form');
  form.replaceChildren(
    h('label', {}, 'Name', h('input', { type: 'text', id: 'f-name', required: true })),
    h('label', {}, 'Category', h('select', { id: 'f-category' }, v.category.map((c) => h('option', { value: c, text: c })))),
    h('label', {}, 'Length', h('select', { id: 'f-length' })),
    ...['sleeve', 'neckline', 'waist_placement', 'rise', 'waist_detail', 'pattern'].map((a) =>
      h('label', { id: `l-${a}` }, nice(a), h('select', { id: `f-${a}` }, optionList(v[a], '(not set)')))),
    h('fieldset', {}, h('legend', { text: 'Occasions' }),
      v.occasion.map((o) => h('label', { class: 'check' }, h('input', { type: 'checkbox', name: 'occ', value: o }), o))),
    h('div', { class: 'row' },
      h('button', { type: 'submit', class: 'primary', id: 'f-submit', text: 'Add item' }),
      h('button', { type: 'button', text: 'Cancel', onclick: resetItemForm })));
  $('f-category').addEventListener('change', syncCategory);
  form.addEventListener('submit', onSaveItem);
  syncCategory();
}

function syncCategory() {
  const v = state.config.vocabulary;
  const cat = $('f-category').value;
  const current = $('f-length').value;
  $('f-length').replaceChildren(...optionList(v.length_by_category[cat], '(not set)'));
  if (v.length_by_category[cat].includes(current)) $('f-length').value = current;
  $('l-rise').hidden = !v.rise_applies_to.includes(cat);
}

function resetItemForm() {
  state.editingId = null;
  $('item-form').reset();
  syncCategory();
  $('item-errors').textContent = '';
  $('item-summary').textContent = 'Add an item';
  $('f-submit').textContent = 'Add item';
}

function editItem(id) {
  const item = state.wardrobe.find((i) => i.id === id);
  if (!item) return;
  state.editingId = id;
  $('item-details').open = true;
  $('item-summary').textContent = 'Edit item';
  $('f-submit').textContent = 'Save changes';
  $('f-name').value = item.name;
  $('f-category').value = item.category;
  syncCategory();
  $('f-length').value = item.length || '';
  for (const a of ['sleeve', 'neckline', 'waist_placement', 'rise', 'waist_detail', 'pattern']) $(`f-${a}`).value = item[a] || '';
  document.querySelectorAll('input[name=occ]').forEach((box) => { box.checked = item.occasions.includes(box.value); });
}

async function onSaveItem(e) {
  e.preventDefault();
  const item = {
    id: state.editingId || `custom-${state.counter++}`,
    name: $('f-name').value.trim(),
    category: $('f-category').value,
    occasions: [...document.querySelectorAll('input[name=occ]:checked')].map((b) => b.value),
  };
  const length = $('f-length').value;
  if (length) item.length = length;
  for (const a of ['sleeve', 'neckline', 'waist_placement', 'rise', 'waist_detail', 'pattern']) {
    const val = $(`f-${a}`).value;
    if (val && !(a === 'rise' && !state.config.vocabulary.rise_applies_to.includes(item.category))) item[a] = val;
  }
  try {
    const { problems } = await getJson('/api/wardrobe/validate', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify([item]) });
    const msgs = Object.values(problems).flat();
    if (msgs.length) { $('item-errors').textContent = msgs.join(' '); return; }
  } catch (err) { $('item-errors').textContent = err.message; return; }
  const idx = state.wardrobe.findIndex((i) => i.id === item.id);
  if (idx >= 0) state.wardrobe[idx] = item; else state.wardrobe.push(item);
  renderWardrobe();
  resetItemForm();
  $('item-details').open = false;
}

/* ---------- recommendations ---------- */

async function onRecommend() {
  $('reco-errors').textContent = '';
  const estimated = state.estimate
    ? { torso_leg: { value: state.estimate.torso_leg.value }, shoulder_hip: { value: state.estimate.shoulder_hip.value } }
    : null;
  try {
    const data = await getJson('/api/recommend', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ estimated, corrections: readObservations(), objective: $('objective').value, occasion: $('occasion').value, wardrobe: state.wardrobe }),
    });
    renderResults(data);
  } catch (err) {
    const problems = err.body && err.body.problems;
    $('reco-errors').textContent = problems ? `${err.message} ${Object.entries(problems).map(([k, v]) => `${k}: ${v.join(' ')}`).join(' ')}` : err.message;
  }
}

function attrLine(m, sign) { return `${nice(m.attribute)} = ${nice(m.value)} (${sign})`; }

function breakdown(ev) {
  if (!ev.rule_traces.length) return h('p', { class: 'note', text: ev.why_not || 'No applicable enabled rule matched this item.' });
  const rows = [];
  for (const t of ev.rule_traces) {
    for (const m of t.matched_attributes) rows.push(h('tr', {}, h('td', { text: t.rule_id }), h('td', { text: `${nice(m.attribute)} = ${nice(m.value)}` }), h('td', { text: '+1' })));
    for (const m of t.reducing_attributes) rows.push(h('tr', {}, h('td', { text: t.rule_id }), h('td', { text: `${nice(m.attribute)} = ${nice(m.value)}` }), h('td', { text: '-1' })));
  }
  rows.push(h('tr', {}, h('td', { text: 'Total' }), h('td', {}), h('td', { text: String(ev.score) })));
  return h('table', {}, h('thead', {}, h('tr', {}, h('th', { text: 'Rule' }), h('th', { text: 'Attribute' }), h('th', { text: 'Points' }))), h('tbody', {}, rows));
}

function ruleBlock(t) {
  const attrs = [...t.matched_attributes.map((m) => attrLine(m, '+1')), ...t.reducing_attributes.map((m) => attrLine(m, '-1'))].join('; ');
  const sources = h('span', {}, t.sources.map((src, i) => [i ? ', ' : '', h('a', { href: src.url, target: '_blank', rel: 'noopener', title: `${src.citation} - ${src.type}`, text: src.id })]));
  return h('div', { class: 'rule' },
    h('dl', {},
      h('dt', { text: 'Proportion observation' }), h('dd', { text: t.observed_proportion }),
      h('dt', { text: 'Selected objective' }), h('dd', { text: t.objective_label }),
      h('dt', { text: 'Garment attributes' }), h('dd', { text: attrs }),
      h('dt', { text: 'Rule' }), h('dd', {}, `${t.rule_id} `, h('span', { class: 'tag warn', text: t.rule_status }), h('span', { class: 'tag', text: t.evidence_strength })),
      h('dt', { text: 'Expected visual effect' }), h('dd', { text: t.expected_visual_effect }),
      h('dt', { text: 'Explanation' }), h('dd', { text: t.explanation }),
      h('dt', { text: 'Source IDs' }), h('dd', {}, sources),
      h('dt', { text: 'Limitation' }), h('dd', { text: t.limitation })));
}

/* generic silhouette with highlighted regions; an illustration, not a depiction of the user */
function hemY(item) {
  const tall = ['top', 'outerwear'].includes(item.category);
  return (tall ? { cropped: 88, hip: 118, long: 152 } : { above_knee: 176, knee: 190, below_knee: 206, midi: 222, ankle: 244 })[item.length];
}
const waistY = (item) => ({ high: 80, mid: 92, low: 106, none: 92 })[item.waist_placement] ?? 92;

function rationaleSvg(item, traces) {
  const id = `ah${state.svgCount++}`;
  const regions = new Set(traces.flatMap((t) => t.regions));
  const notes = [];
  const svg = s('svg', { class: 'rationale', viewBox: '0 0 140 270', role: 'img', 'aria-labelledby': `${id}t ${id}d` },
    s('title', { id: `${id}t` }, `Visual rationale for ${item.name}`),
    s('defs', {}, s('marker', { id: id, markerWidth: 6, markerHeight: 6, refX: 5, refY: 3, orient: 'auto' }, s('path', { d: 'M0,0 L6,3 L0,6 z', fill: '#0f766e' }))));
  svg.append(
    s('circle', { class: 'sil', cx: 70, cy: 24, r: 13 }),
    s('path', { class: 'sil', d: 'M52 46 Q70 40 88 46 L92 120 Q70 128 48 120 Z' }),
    s('path', { class: 'sil-line', d: 'M52 48 L38 118', 'stroke-width': 8 }),
    s('path', { class: 'sil-line', d: 'M88 48 L102 118', 'stroke-width': 8 }),
    s('path', { class: 'sil-line', d: 'M58 124 L56 258', 'stroke-width': 14 }),
    s('path', { class: 'sil-line', d: 'M82 124 L84 258', 'stroke-width': 14 }));
  const arrow = (x1, y, x2) => s('path', { class: 'arrow', d: `M${x1} ${y} L${x2} ${y}`, 'marker-end': `url(#${id})` });
  if (regions.has('waist')) {
    const y = waistY(item);
    svg.append(s('rect', { class: 'hl-fill', x: 46, y: y - 3, width: 48, height: 6 }), arrow(128, y, 98));
    notes.push(`waist area (waist placement: ${nice(item.waist_placement || 'not set')})`);
  }
  if (regions.has('hem') && item.length) {
    const y = hemY(item);
    svg.append(s('path', { class: 'hl', d: `M40 ${y} L100 ${y}`, 'stroke-dasharray': '4 3' }), arrow(128, y, 104));
    notes.push(`hem line (length: ${nice(item.length)})`);
  }
  if (regions.has('neckline')) {
    svg.append(s('path', { class: 'hl', d: 'M60 44 L70 56 L80 44' }));
    notes.push(`neckline (${nice(item.neckline || 'not set')})`);
  }
  if (regions.has('sleeve')) {
    svg.append(s('path', { class: 'hl', d: 'M52 48 L38 118', 'stroke-width': 3, opacity: 0.8 }), s('path', { class: 'hl', d: 'M88 48 L102 118', 'stroke-width': 3, opacity: 0.8 }));
    notes.push(`sleeves (${nice(item.sleeve || 'not set')})`);
  }
  svg.append(s('desc', { id: `${id}d` },
    `Generic silhouette, not a depiction of you. Highlighted: ${notes.join('; ') || 'nothing'}.`));
  return svg;
}

function renderResults(data) {
  $('step-results').hidden = false;
  $('results-banner').textContent = `${data.rule_set_status}. Objective: ${data.objective_label}. Occasion: ${data.occasion}.`;
  $('results-message').textContent = data.message || '';
  $('results').replaceChildren(...data.recommended.map((ev) => h('article', { class: 'card' },
    h('div', {},
      h('h3', { text: `#${ev.rank} ${ev.item.name}` }),
      h('p', {}, `Score ${ev.score > 0 ? '+' : ''}${ev.score}`, h('span', { class: 'tag', text: ev.item.category }), h('span', { class: 'tag', text: ev.item.occasions.join(', ') })),
      ev.rule_traces.map(ruleBlock),
      h('details', {}, h('summary', { text: 'Why this score?' }), breakdown(ev))),
    rationaleSvg(ev.item, ev.rule_traces))));
  $('others-body').replaceChildren(
    ...data.not_recommended.map((ev) => h('details', {}, h('summary', { text: `${ev.item.name} - score ${ev.score}` }), breakdown(ev))),
    data.excluded_by_occasion.length ? h('p', { class: 'note', text: `Not tagged for this occasion: ${data.excluded_by_occasion.map((x) => x.item.name).join(', ')}.` }) : null);
  $('skipped-rules-body').replaceChildren(...data.rules_not_applied.map((r) => h('li', { text: `${r.rule_id}: ${r.reason}` })));
  $('step-results').scrollIntoView({ behavior: 'smooth' });
}

init().catch((err) => { $('banner').textContent = `Failed to start: ${err.message}`; });
