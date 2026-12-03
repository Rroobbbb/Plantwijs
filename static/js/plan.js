/**
 * Beplantingsplan-maker: van "dit past hier" naar "dit ga ik aanleggen".
 *
 * De gebruiker kiest in een modal de vormen uit zijn advies (top-5 plus
 * "past hier ook"), geeft per vorm een hoeveelheid op (meters, m² of stuks)
 * en krijgt een concreet plan terug van /api/plan: aantallen per soort,
 * plantmateriaal, plantperiode, aanleg- en beheeradvies.
 */

import { esc, qs, text, toast } from './dom.js';

let context = null; // laatste /advies/geo-antwoord (voor de vormenkeuze)
let opties = null; // cache van /api/plan/vormen
let keuze = new Map(); // id → {aan:boolean, waarde:string} zolang de modal leeft
let laatsteParams = null; // query-params van het laatste berekende plan

/**
 * Onthoud het advies van de huidige plek en toon/verberg de plan-knop.
 * @param {Object|null} data Antwoord van /advies/geo, of null bij reset.
 */
export function setPlanContext(data) {
  context = data && typeof data === 'object' ? data : null;
  keuze = new Map();
  laatsteParams = null;
  const bar = qs('#planBar');
  if (bar) {
    const heeftVormen = !!(context && Array.isArray(context.aanbevolen_beplanting)
      && context.aanbevolen_beplanting.length);
    bar.hidden = !heeftVormen;
  }
}

export function initPlan() {
  qs('#btnPlan')?.addEventListener('click', openModal);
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
    return `
      <div class="plan-row" data-id="${esc(optie.id)}">
        <label class="plan-check">
          <input type="checkbox" data-plan-aan ${aan ? 'checked' : ''}>
          <span>${esc(naam)}</span>
          <span class="plan-badge${best ? ' best' : ''}">${esc(badge)}</span>
        </label>
        <span class="plan-amount">
          <input type="number" data-plan-waarde inputmode="decimal"
                 min="${esc(String(optie.min ?? 1))}" max="${esc(String(optie.max ?? 100000))}"
                 step="1" value="${esc(String(waarde))}"
                 aria-label="${esc(text(optie.invoer_label) || `hoeveelheid in ${eenheid}`)}">
          <span class="plan-unit">${eenheid}</span>
        </span>
        ${optie.advies_only ? '<p class="plan-note plan-note-rij">Geen plantaantallen: je krijgt aanleg- en beheeradvies.</p>' : ''}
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
  renderResultaat(plan);
}

function renderResultaat(plan) {
  const body = qs('#planBody');
  if (!body) return;
  const vormen = Array.isArray(plan.vormen) ? plan.vormen : [];
  if (!vormen.length) {
    fout('Voor de gekozen vormen is geen plan te maken.');
    return;
  }

  const kaarten = vormen.map((v) => {
    const soorten = Array.isArray(v.soorten) ? v.soorten : [];
    const hoeveelheid = `${Number(v.hoeveelheid) % 1 ? Number(v.hoeveelheid).toFixed(1) : Number(v.hoeveelheid).toFixed(0)} ${esc(text(v.eenheid_label))}`;
    return `
      <article class="plan-result-card">
        <h3 class="plan-result-title">${esc(text(v.vorm))} <span class="plan-result-sub">— ${hoeveelheid}</span></h3>
        ${v.aantal_planten
          ? `<p class="plan-count">${esc(String(v.aantal_planten))} planten nodig</p>
             <div class="species-chips">${soorten
               .map((s) => `<span class="species-chip">${esc(String(s.aantal))} × ${esc(text(s.soort))}</span>`)
               .join('')}</div>`
          : '<p class="plan-note">Geen plantaantallen voor deze vorm; zie het aanlegadvies.</p>'}
        ${text(v.materiaal) ? `<p class="plan-kv"><strong>Plantmateriaal:</strong> ${esc(text(v.materiaal))}</p>` : ''}
        ${text(v.plantperiode) ? `<p class="plan-kv"><strong>Wanneer planten:</strong> ${esc(text(v.plantperiode))}</p>` : ''}
        ${text(v.aanleg) ? `<p class="plan-kv"><strong>Aanleg:</strong> ${esc(text(v.aanleg))}</p>` : ''}
        ${text(v.beheer) ? `<p class="plan-kv"><strong>Beheer:</strong> ${esc(text(v.beheer))}</p>` : ''}
        ${text(v.bron) ? `<p class="plan-bron">Bron: ${esc(text(v.bron))}</p>` : ''}
      </article>`;
  }).join('');

  body.innerHTML = `
    ${kaarten}
    ${plan.totaal_planten ? `<p class="plan-total">Totaal: ${esc(String(plan.totaal_planten))} planten</p>` : ''}
    <p class="plan-note">${esc(text(plan.disclaimer))}</p>
    <div class="plan-actions">
      <button type="button" class="btn btn-quiet" id="planTerug">Aanpassen</button>
      <button type="button" class="btn btn-quiet" id="planKopieer">Kopieer als tekst</button>
      <button type="button" class="btn btn-primary" id="planDownload">Download (.md)</button>
    </div>`;

  qs('#planTerug')?.addEventListener('click', renderFormulier);
  qs('#planKopieer')?.addEventListener('click', async () => {
    const md = await haalPlanMd();
    if (!md) return;
    try {
      await navigator.clipboard.writeText(md);
      toast('Plan gekopieerd.');
    } catch (err) {
      toast('Kopiëren lukte niet; gebruik Download.');
    }
  });
  qs('#planDownload')?.addEventListener('click', async () => {
    const md = await haalPlanMd();
    if (!md) return;
    const blob = new Blob([md], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'beplantingsplan.md';
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 2000);
  });
}

async function haalPlanMd() {
  if (!laatsteParams) return '';
  try {
    const params = new URLSearchParams(laatsteParams);
    params.set('format', 'md');
    const r = await fetch(`/api/plan?${params.toString()}`);
    if (!r.ok) throw new Error(`plan_md_${r.status}`);
    return await r.text();
  } catch (err) {
    toast('Het plan kon niet worden opgehaald.');
    return '';
  }
}
