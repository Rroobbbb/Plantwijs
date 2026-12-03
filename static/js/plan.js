/**
 * Beplantingsplan-maker: van "dit past hier" naar "dit ga ik aanleggen".
 *
 * De gebruiker kiest in een modal de vormen uit zijn advies (top-5 plus
 * "past hier ook"), geeft per vorm een hoeveelheid op (meters, m² of stuks)
 * en krijgt een concreet plan terug van /api/plan: aantallen per soort,
 * plantmateriaal, plantperiode, aanleg- en beheeradvies.
 *
 * In het resultaat zijn de soorten tegels met een afbeelding (of een
 * initialen-tegel zolang er geen foto is): klik een soort uit of aan en de
 * aantallen worden opnieuw verdeeld over de overgebleven soorten. Het plan is
 * te downloaden als tekst en als volledig erfadvies-rapport (PDF, inclusief
 * landschapsverhaal en soortenlijst).
 */

import { esc, qs, text, toast } from './dom.js';

let context = null; // laatste /advies/geo-antwoord (voor de vormenkeuze + locatie)
let opties = null; // cache van /api/plan/vormen
let keuze = new Map(); // vorm-id → {aan:boolean, waarde:string} zolang de modal leeft
let laatsteParams = null; // URLSearchParams van het laatste berekende plan
let laatstePlan = null; // JSON-antwoord van /api/plan
let uitgezet = new Map(); // vorm-id → Set(soortnaam) die de gebruiker uitzette

/**
 * Onthoud het advies van de huidige plek en toon/verberg de plan-knop.
 * @param {Object|null} data Antwoord van /advies/geo, of null bij reset.
 */
export function setPlanContext(data) {
  context = data && typeof data === 'object' ? data : null;
  keuze = new Map();
  laatsteParams = null;
  laatstePlan = null;
  uitgezet = new Map();
  const bar = qs('#planBar');
  if (bar) {
    const heeftVormen = !!(context && Array.isArray(context.aanbevolen_beplanting)
      && context.aanbevolen_beplanting.length);
    bar.hidden = !heeftVormen;
  }
}

export function initPlan() {
  qs('#btnPlan')?.addEventListener('click', openModal);
  // Eén gedelegeerde listener voor de soort-tegels (re-renders stapelen anders).
  qs('#planBody')?.addEventListener('change', bijSoortToggle);
  const modal = qs('#planModal');
  if (!modal) return;
  modal.addEventListener('click', (ev) => {
    const doel = /** @type {Element} */ (ev.target);
    if (doel.closest('[data-plan-close]')) closeModal();
  });
  document.addEventListener('keydown', (ev) => {
    if (ev.key === 'Escape' && !modal.hidden) closeModal();
  });
}

function openModal() {
  const modal = qs('#planModal');
  if (!modal) return;
  modal.hidden = false;
  document.body.classList.add('plan-open');
  renderFormulier();
}

function closeModal() {
  const modal = qs('#planModal');
  if (modal) modal.hidden = true;
  document.body.classList.remove('plan-open');
}

async function laadOpties() {
  if (opties) return opties;
  const r = await fetch('/api/plan/vormen');
  if (!r.ok) throw new Error(`plan_vormen_${r.status}`);
  opties = await r.json();
  return opties;
}

/** De vormen van deze plek, in adviesvolgorde, met badge. */
function adviesVormen() {
  const top = Array.isArray(context?.aanbevolen_beplanting) ? context.aanbevolen_beplanting : [];
  const ook = Array.isArray(context?.ook_passend) ? context.ook_passend : [];
  return [
    ...top.map((v) => ({ naam: text(v.vorm), badge: 'past het best', best: true })),
    ...ook.map((v) => ({ naam: text(v.vorm), badge: 'past ook', best: false })),
  ].filter((v) => v.naam);
}

function fout(melding) {
  const body = qs('#planBody');
  if (body) {
    body.innerHTML = `
      <p class="plan-note">${esc(melding)}</p>
      <div class="plan-actions">
        <button type="button" class="btn btn-primary" id="planRetry">Opnieuw proberen</button>
      </div>`;
    qs('#planRetry')?.addEventListener('click', renderFormulier);
  }
}

/* ───────────────────────── stap 1: vormen kiezen ───────────────────────── */

async function renderFormulier() {
  const body = qs('#planBody');
  if (!body) return;
  body.innerHTML = '<p class="plan-note">Rekenregels laden…</p>';

  let data;
  try {
    data = await laadOpties();
  } catch (err) {
    fout('De rekenregels konden niet worden geladen. Controleer je verbinding.');
    return;
  }
  if (!data.beschikbaar) {
    fout('De planner is op dit moment niet beschikbaar.');
    return;
  }

  const perNaam = new Map((data.vormen || []).map((o) => [o.naam, o]));
  const rows = adviesVormen()
    .map((v) => ({ ...v, optie: perNaam.get(v.naam) }))
    .filter((v) => v.optie);
  if (!rows.length) {
    fout('Voor de vormen van deze plek zijn nog geen rekenregels beschikbaar.');
    return;
  }

  const rijHtml = rows.map(({ naam, badge, best, optie }) => {
    const bewaard = keuze.get(optie.id);
    const aan = bewaard ? bewaard.aan : false;
    const waarde = bewaard?.waarde ?? (optie.standaard ?? optie.min ?? 1);
    const eenheid = esc(text(optie.eenheid_label) || optie.eenheid);
    const kort = text(optie.kort);
    return `
      <div class="plan-row" data-id="${esc(optie.id)}">
        <img class="plan-vorm-thumb" src="/static/assets/vormen/${esc(optie.id)}.svg"
             alt="" loading="lazy" onerror="this.style.visibility='hidden'">
        <div class="plan-row-main">
          <label class="plan-check">
            <input type="checkbox" data-plan-aan ${aan ? 'checked' : ''}>
            <span>${esc(naam)}</span>
            <span class="plan-badge${best ? ' best' : ''}">${esc(badge)}</span>
          </label>
          ${kort ? `<p class="plan-kort">${esc(kort)}</p>` : ''}
          <span class="plan-amount">
            <input type="number" data-plan-waarde inputmode="decimal"
                   min="${esc(String(optie.min ?? 1))}" max="${esc(String(optie.max ?? 100000))}"
                   step="1" value="${esc(String(waarde))}"
                   aria-label="${esc(text(optie.invoer_label) || `hoeveelheid in ${eenheid}`)}">
            <span class="plan-unit">${eenheid}</span>
          </span>
          ${optie.advies_only ? '<p class="plan-note plan-note-rij">Geen plantaantallen: je krijgt aanleg- en beheeradvies.</p>' : ''}
        </div>
      </div>`;
  }).join('');

  body.innerHTML = `
    <p class="plan-intro">
      Vink aan wat je wilt aanleggen en pas de hoeveelheid aan. De volgorde is
      die van je advies: bovenaan wat het best bij dit landschap past.
    </p>
    <form id="planForm">${rijHtml}
      <div class="plan-actions">
        <button type="submit" class="btn btn-accent">Bereken mijn plan</button>
      </div>
    </form>`;

  const form = qs('#planForm');
  form?.addEventListener('change', () => bewaarKeuze(form));
  form?.addEventListener('submit', (ev) => {
    ev.preventDefault();
    bewaarKeuze(form);
    berekenPlan();
  });
}

function bewaarKeuze(form) {
  for (const rij of form.querySelectorAll('.plan-row')) {
    const id = rij.getAttribute('data-id') || '';
    const aan = /** @type {HTMLInputElement|null} */ (rij.querySelector('[data-plan-aan]'))?.checked || false;
    const waarde = /** @type {HTMLInputElement|null} */ (rij.querySelector('[data-plan-waarde]'))?.value || '';
    if (id) keuze.set(id, { aan, waarde });
  }
}

function gekozenParams() {
  const params = new URLSearchParams();
  for (const [id, k] of keuze) {
    const waarde = Number.parseFloat(String(k.waarde).replace(',', '.'));
    if (k.aan && Number.isFinite(waarde) && waarde > 0) {
      params.append('vorm', `${id}:${waarde}`);
    }
  }
  return params;
}

async function berekenPlan() {
  const params = gekozenParams();
  if (![...params.keys()].length) {
    toast('Vink eerst minstens één vorm aan.');
    return;
  }
  const body = qs('#planBody');
  if (body) body.innerHTML = '<p class="plan-note">Plan berekenen…</p>';
  let plan;
  try {
    const r = await fetch(`/api/plan?${params.toString()}`);
    if (!r.ok) throw new Error(`plan_${r.status}`);
    plan = await r.json();
  } catch (err) {
    fout('Het plan kon niet worden berekend. Probeer het opnieuw.');
    return;
  }
  laatsteParams = params;
  laatstePlan = plan;
  uitgezet = new Map();
  renderResultaat();
}

/* ───────────────────────── stap 2: het plan ───────────────────────── */

/** Verdeel een totaal gelijkmatig (grootste-rest) over soortnamen. */
function verdeel(totaal, namen) {
  if (!namen.length || !totaal) return new Map();
  const basis = Math.floor(totaal / namen.length);
  let rest = totaal - basis * namen.length;
  const uit = new Map();
  for (const naam of namen) {
    uit.set(naam, basis + (rest > 0 ? 1 : 0));
    if (rest > 0) rest -= 1;
  }
  return uit;
}

/** De soorten van een vorm met actuele aantallen, rekening houdend met uitgezette soorten. */
function actueleSoorten(v) {
  const alle = (Array.isArray(v.soorten) ? v.soorten : [])
    .map((s) => text(s.soort)).filter(Boolean);
  const uit = uitgezet.get(v.id) || new Set();
  const actief = alle.filter((naam) => !uit.has(naam));
  const aantallen = verdeel(v.aantal_planten || 0, actief);
  return alle.map((naam) => ({
    naam,
    actief: !uit.has(naam),
    aantal: aantallen.get(naam) || 0,
  }));
}

function soortTegelHtml(vormId, s) {
  const latijn = (s.naam.match(/\(([^)]+)\)\s*$/) || [])[1] || s.naam;
  const slug = latijn.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const nederlands = s.naam.replace(/\s*\([^)]*\)\s*$/, '');
  const initialen = nederlands.split(/\s+/).slice(0, 2).map((w) => w[0] || '').join('').toUpperCase();
  return `
    <label class="plan-soort${s.actief ? '' : ' uit'}" data-vorm="${esc(vormId)}" data-soort="${esc(s.naam)}">
      <input type="checkbox" class="plan-soort-check" data-plan-soort ${s.actief ? 'checked' : ''}>
      <span class="plan-soort-foto" data-ini="${esc(initialen)}"><img
        src="/static/assets/soorten/${esc(slug)}.jpg" alt="" loading="lazy"
        onerror="this.remove()"></span>
      <span class="plan-soort-aantal">${s.actief ? `${s.aantal} ×` : 'uit het plan'}</span>
      <span class="plan-soort-naam">${esc(s.naam)}</span>
    </label>`;
}

function renderResultaat() {
  const body = qs('#planBody');
  const plan = laatstePlan;
  if (!body || !plan) return;
  const vormen = Array.isArray(plan.vormen) ? plan.vormen : [];
  if (!vormen.length) {
    fout('Voor de gekozen vormen is geen plan te maken.');
    return;
  }

  let totaal = 0;
  const kaarten = vormen.map((v) => {
    const hoeveelheid = `${Number(v.hoeveelheid) % 1 ? Number(v.hoeveelheid).toFixed(1) : Number(v.hoeveelheid).toFixed(0)} ${esc(text(v.eenheid_label))}`;
    let soortenHtml = '';
    let kop = '';
    if (v.aantal_planten) {
      const soorten = actueleSoorten(v);
      const actiefTotaal = soorten.reduce((som, s) => som + (s.actief ? s.aantal : 0), 0);
      totaal += actiefTotaal;
      kop = actiefTotaal
        ? `<p class="plan-count">${actiefTotaal} planten nodig</p>`
        : '<p class="plan-note">Alle soorten staan uit; zet er minstens één aan.</p>';
      soortenHtml = `
        <div class="plan-soorten">${soorten.map((s) => soortTegelHtml(v.id, s)).join('')}</div>
        <p class="plan-note">Klik een soort aan of uit; de aantallen verdelen zich opnieuw.</p>`;
    } else {
      kop = '<p class="plan-note">Geen plantaantallen voor deze vorm; zie het aanlegadvies.</p>';
    }
    return `
      <article class="plan-result-card">
        <h3 class="plan-result-title">${esc(text(v.vorm))} <span class="plan-result-sub">— ${hoeveelheid}</span></h3>
        ${kop}
        ${soortenHtml}
        ${text(v.materiaal) ? `<p class="plan-kv"><strong>Plantmateriaal:</strong> ${esc(text(v.materiaal))}</p>` : ''}
        ${text(v.plantperiode) ? `<p class="plan-kv"><strong>Wanneer planten:</strong> ${esc(text(v.plantperiode))}</p>` : ''}
        ${text(v.aanleg) ? `<p class="plan-kv"><strong>Aanleg:</strong> ${esc(text(v.aanleg))}</p>` : ''}
        ${text(v.beheer) ? `<p class="plan-kv"><strong>Beheer:</strong> ${esc(text(v.beheer))}</p>` : ''}
        ${text(v.bron) ? `<p class="plan-bron">Bron: ${esc(text(v.bron))}</p>` : ''}
      </article>`;
  }).join('');

  body.innerHTML = `
    ${kaarten}
    ${totaal ? `<p class="plan-total">Totaal: ${totaal} planten</p>` : ''}
    <p class="plan-note">${esc(text(plan.disclaimer))}</p>
    <div class="plan-actions">
      <button type="button" class="btn btn-quiet" id="planTerug">Aanpassen</button>
      <button type="button" class="btn btn-quiet" id="planKopieer">Kopieer als tekst</button>
      <button type="button" class="btn btn-quiet" id="planDownload">Download (.md)</button>
      <button type="button" class="btn btn-accent" id="planPdf">Erfadvies-rapport (PDF)</button>
    </div>
    <p class="plan-note">
      Het PDF-rapport bundelt alles: jouw plek, het landschapsverhaal, de
      wortelruimte, dit beplantingsplan en de passende soortenlijst.
    </p>`;

  qs('#planTerug')?.addEventListener('click', renderFormulier);
  qs('#planKopieer')?.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(bouwPlanTekst());
      toast('Plan gekopieerd.');
    } catch (err) {
      toast('Kopiëren lukte niet; gebruik Download.');
    }
  });
  qs('#planDownload')?.addEventListener('click', () => {
    const blob = new Blob([bouwPlanTekst()], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'beplantingsplan.md';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 2000);
  });
  qs('#planPdf')?.addEventListener('click', () => {
    const loc = context?.locatie || {};
    if (!Number.isFinite(loc.lat) || !Number.isFinite(loc.lon) || !laatsteParams) {
      toast('Geen locatie bekend voor het rapport.');
      return;
    }
    const params = new URLSearchParams(laatsteParams);
    params.set('lat', String(loc.lat));
    params.set('lon', String(loc.lon));
    window.open(`/advies/pdf?${params.toString()}`, '_blank', 'noopener');
  });
}

function bijSoortToggle(ev) {
  const doel = /** @type {Element} */ (ev.target);
  if (!doel.matches?.('[data-plan-soort]')) return;
  const tegel = doel.closest('.plan-soort');
  const vormId = tegel?.getAttribute('data-vorm') || '';
  const soort = tegel?.getAttribute('data-soort') || '';
  if (!vormId || !soort) return;
  const set = uitgezet.get(vormId) || new Set();
  if (/** @type {HTMLInputElement} */ (doel).checked) set.delete(soort);
  else set.add(soort);
  uitgezet.set(vormId, set);
  renderResultaat();
}

/* ───────────────────────── plan als tekst (met jouw soortkeuze) ───────────────────────── */

function bouwPlanTekst() {
  const plan = laatstePlan || {};
  const regels = ['# Jouw beplantingsplan', ''];
  let totaal = 0;
  for (const v of plan.vormen || []) {
    const h = Number(v.hoeveelheid);
    const getal = Number.isFinite(h) ? (h % 1 ? h.toFixed(1) : h.toFixed(0)) : text(v.hoeveelheid);
    regels.push(`## ${text(v.vorm)} — ${getal} ${text(v.eenheid_label)}`, '');
    if (v.aantal_planten) {
      const soorten = actueleSoorten(v).filter((s) => s.actief && s.aantal > 0);
      const som = soorten.reduce((acc, s) => acc + s.aantal, 0);
      totaal += som;
      regels.push(`**Benodigde planten:** ${som}`, '');
      for (const s of soorten) regels.push(`- ${s.naam}: ${s.aantal}`);
      regels.push('');
    }
    if (text(v.materiaal)) regels.push(`**Plantmateriaal:** ${text(v.materiaal)}`, '');
    if (text(v.plantperiode)) regels.push(`**Wanneer planten:** ${text(v.plantperiode)}`, '');
    if (text(v.aanleg)) regels.push(`**Aanleg:** ${text(v.aanleg)}`, '');
    if (text(v.beheer)) regels.push(`**Beheer:** ${text(v.beheer)}`, '');
    if (text(v.bron)) regels.push(`*Bron: ${text(v.bron)}*`, '');
  }
  if (totaal) regels.push(`**Totaal benodigde planten: ${totaal}**`, '');
  if (text(plan.disclaimer)) regels.push(text(plan.disclaimer), '');
  return regels.join('\n');
}
