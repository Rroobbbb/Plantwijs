/**
 * Beplantingsplan-maker: van "dit past hier" naar "dit ga ik aanleggen".
 *
 * Stap 1 — kies je elementen: fotokaarten van alle vormen die hier passen
 * (adviesvolgorde), met korte uitleg; aanvinken opent het hoeveelheid-veld.
 * Stap 2 — jouw plan: totaal, per vorm de soorten als fototegels (klik een
 * soort uit of aan en de aantallen verdelen zich opnieuw), plantmateriaal,
 * plantperiode, aanleg en beheer.
 *
 * De hoofdknoppen staan in een vaste voet van de dialoog (#planFoot), zodat
 * ze altijd in beeld zijn. Het plan is te downloaden als tekst en als
 * volledig erfadvies-rapport (PDF, inclusief landschapsverhaal en
 * soortenlijst); de "PDF-rapport"-knop in het paneel neemt het laatste
 * berekende plan ook mee (zie huidigePlanParams).
 */

import { esc, qs, text, toast } from './dom.js';

let context = null; // laatste /advies/geo-antwoord (voor de vormenkeuze + locatie)
let opties = null; // cache van /api/plan/vormen
let keuze = new Map(); // vorm-id → {aan:boolean, waarde:string} zolang de modal leeft
let laatsteParams = null; // URLSearchParams van het laatste berekende plan
let laatstePlan = null; // JSON-antwoord van /api/plan
// vorm-id → Map(soortnaam → aantal). 0 = soort staat uit. Vormen met
// soortkeuze "een" (knotbomen, laan, leiboom …) stárten met één soort,
// maar afwijken en mengen mag altijd.
let soortAantal = new Map();
// vorm-id's waar de gebruiker zelf met plus/min heeft bijgesteld: daar
// herverdelen we niet meer automatisch bij aan- en uitzetten.
let handmatig = new Set();

/**
 * Onthoud het advies van de huidige plek en toon/verberg de plan-knop.
 * @param {Object|null} data Antwoord van /advies/geo, of null bij reset.
 */
export function setPlanContext(data) {
  context = data && typeof data === 'object' ? data : null;
  keuze = new Map();
  laatsteParams = null;
  laatstePlan = null;
  soortAantal = new Map();
  handmatig = new Set();
  const bar = qs('#planBar');
  if (bar) {
    const heeftVormen = !!(context && Array.isArray(context.aanbevolen_beplanting)
      && context.aanbevolen_beplanting.length);
    bar.hidden = !heeftVormen;
  }
}

/**
 * De vorm- en kies-parameters van het laatste berekende plan, voor het
 * erfadvies-rapport (PDF). Null zolang er geen plan is berekend. De
 * kies-parameters zorgen dat het rapport dezelfde soorten rekent als het
 * scherm (bijvoorbeeld alleen schietwilg voor de knotbomenrij).
 * @returns {URLSearchParams|null}
 */
export function huidigePlanParams() {
  if (!laatsteParams) return null;
  const params = new URLSearchParams(laatsteParams);
  for (const kies of kiesParams()) params.append('kies', kies);
  return params;
}

/** Slug van een soortnaam: de Latijnse naam tussen haakjes (zelfde regel als de server). */
function soortSlug(naam) {
  const latijn = (String(naam).match(/\(([^)]+)\)\s*$/) || [])[1] || String(naam);
  return latijn.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

/** `kies=<vorm>:<slug>=<aantal>,…` voor vormen waar de verdeling afwijkt
 *  van wat de server standaard rekende — met de aantallen erbij, zodat het
 *  rapport exact overneemt wat op het scherm staat. */
function kiesParams() {
  const uit = [];
  for (const v of laatstePlan?.vormen || []) {
    if (!v.aantal_planten) continue;
    const aantallen = soortAantal.get(v.id);
    if (!aantallen) continue;
    const server = new Map((Array.isArray(v.soorten) ? v.soorten : [])
      .map((s) => [text(s.soort), Number(s.aantal) || 0]));
    const zelfde = [...aantallen.entries()]
      .every(([naam, n]) => (server.get(naam) || 0) === n);
    if (zelfde) continue;
    const delen = [...aantallen.entries()]
      .filter(([, n]) => n > 0)
      .map(([naam, n]) => `${soortSlug(naam)}=${n}`);
    if (delen.length) uit.push(`${v.id}:${delen.join(',')}`);
  }
  return uit;
}

export function initPlan() {
  qs('#btnPlan')?.addEventListener('click', openModal);

  const body = qs('#planBody');
  // Eén gedelegeerde set listeners: re-renders stapelen anders handlers.
  body?.addEventListener('change', (ev) => {
    const doel = /** @type {Element} */ (ev.target);
    if (doel.matches?.('[data-plan-soort]')) {
      bijSoortToggle(doel);
    } else if (doel.matches?.('[data-plan-aan], [data-plan-waarde]')) {
      bewaarKeuze();
      if (doel.matches('[data-plan-aan]')) verfKaart(doel);
      verfVoetFormulier();
    }
  });
  body?.addEventListener('click', (ev) => {
    const doel = /** @type {Element} */ (ev.target);

    // Plus/min op een soorttegel (stap 2).
    const stapKnop = doel.closest?.('[data-plan-stap]');
    if (stapKnop) {
      ev.preventDefault();
      bijSoortStap(stapKnop);
      return;
    }
    // Herstelknopje: terug naar de standaardverdeling van deze vorm.
    const resetKnop = doel.closest?.('[data-plan-reset]');
    if (resetKnop) {
      herstelVerdeling(resetKnop.getAttribute('data-plan-reset') || '');
      return;
    }

    // De hele fotokaart klikt aan/uit. Kliks binnen een label (naam, vinkje)
    // toggelt de browser zelf al — die hier nóg eens omzetten zou de klik
    // per saldo tenietdoen. Invoerveld en knoppen blijven ook buiten schot.
    const kaart = doel.closest?.('.plan-pick');
    if (!kaart || doel.closest('input, label, a, button')) return;
    const vink = /** @type {HTMLInputElement|null} */ (kaart.querySelector('[data-plan-aan]'));
    if (!vink) return;
    vink.checked = !vink.checked;
    bewaarKeuze();
    verfKaart(vink);
    verfVoetFormulier();
  });

  qs('#planFoot')?.addEventListener('click', (ev) => {
    const knop = /** @type {Element} */ (ev.target).closest('[data-plan-actie]');
    if (!knop) return;
    const actie = knop.getAttribute('data-plan-actie');
    if (actie === 'bereken') berekenPlan();
    else if (actie === 'terug') renderFormulier();
    else if (actie === 'kopieer') kopieerPlan();
    else if (actie === 'download') downloadPlan();
    else if (actie === 'pdf') openPdf();
  });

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
  if (laatstePlan) renderResultaat();
  else renderFormulier();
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

/** Zet de stappenindicator en de voetinhoud. */
function setStap(nummer, voetHtml) {
  for (const li of document.querySelectorAll('#planStappen .plan-stap')) {
    li.classList.toggle('is-actief', li.getAttribute('data-stap') === String(nummer));
    li.classList.toggle('is-af', Number(li.getAttribute('data-stap')) < nummer);
  }
  const voet = qs('#planFoot');
  if (voet) {
    voet.innerHTML = voetHtml || '';
    voet.hidden = !voetHtml;
  }
}

/** De vormen van deze plek, in adviesvolgorde, met badge en vorm-id. */
function adviesVormen() {
  const top = Array.isArray(context?.aanbevolen_beplanting) ? context.aanbevolen_beplanting : [];
  const ook = Array.isArray(context?.ook_passend) ? context.ook_passend : [];
  return [
    ...top.map((v) => ({ id: text(v.id), naam: text(v.vorm), badge: 'past het best', best: true })),
    ...ook.map((v) => ({ id: text(v.id), naam: text(v.vorm), badge: 'past ook', best: false })),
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
  setStap(1, '');
}

/** Fotoblok met nette terugval: foto → pictogram → geen beeld. */
function vormFotoHtml(id, klas) {
  const veilig = esc(String(id || '').replace(/[^a-z0-9_-]/g, ''));
  if (!veilig) return `<span class="${klas} is-leeg"></span>`;
  return `
    <span class="${klas}"><img src="/static/assets/vormen/${veilig}.jpg" alt="" loading="lazy"
      onerror="if(this.src.endsWith('.jpg')){this.src='/static/assets/vormen/${veilig}.svg';}else{this.parentElement.classList.add('is-leeg');this.remove();}"></span>`;
}

/* ───────────────────────── stap 1: elementen kiezen ───────────────────────── */

async function renderFormulier() {
  const body = qs('#planBody');
  if (!body) return;
  body.innerHTML = '<p class="plan-note">Rekenregels laden…</p>';
  setStap(1, '');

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

  const perId = new Map((data.vormen || []).map((o) => [o.id, o]));
  const perNaam = new Map((data.vormen || []).map((o) => [o.naam, o]));
  const rows = adviesVormen()
    .map((v) => ({ ...v, optie: perId.get(v.id) || perNaam.get(v.naam) }))
    .filter((v) => v.optie);
  if (!rows.length) {
    fout('Voor de vormen van deze plek zijn nog geen rekenregels beschikbaar.');
    return;
  }

  const kaarten = rows.map(({ naam, badge, best, optie }) => {
    const bewaard = keuze.get(optie.id);
    const aan = bewaard ? bewaard.aan : false;
    const waarde = bewaard?.waarde ?? (optie.standaard ?? optie.min ?? 1);
    const eenheid = esc(text(optie.eenheid_label) || optie.eenheid);
    const kort = text(optie.kort);
    return `
      <article class="plan-pick${aan ? ' is-aan' : ''}" data-id="${esc(optie.id)}">
        ${vormFotoHtml(optie.id, 'plan-pick-foto')}
        <div class="plan-pick-body">
          <label class="plan-pick-kop">
            <input type="checkbox" class="sr-only" data-plan-aan ${aan ? 'checked' : ''}
                   aria-label="${esc(naam)} opnemen in het plan">
            <span class="plan-pick-vink" aria-hidden="true"></span>
            <span class="plan-pick-naam">${esc(naam)}</span>
            <span class="plan-badge${best ? ' best' : ''}">${esc(badge)}</span>
          </label>
          ${kort ? `<p class="plan-kort">${esc(kort)}</p>` : ''}
          <span class="plan-pick-invoer plan-amount">
            <label class="plan-amount-label">
              ${esc(text(optie.invoer_label) || `hoeveelheid in ${eenheid}`)}
              <span class="plan-amount-veld">
                <input type="number" data-plan-waarde inputmode="decimal"
                       min="${esc(String(optie.min ?? 1))}" max="${esc(String(optie.max ?? 100000))}"
                       step="1" value="${esc(String(waarde))}">
                <span class="plan-unit">${eenheid}</span>
              </span>
            </label>
          </span>
          ${optie.advies_only ? '<p class="plan-note plan-note-rij">Geen plantaantallen: je krijgt aanleg- en beheeradvies.</p>' : ''}
        </div>
      </article>`;
  }).join('');

  body.innerHTML = `
    <p class="plan-intro">
      Kies wat je wilt aanleggen; bovenaan staat wat het best bij dit landschap
      past. Aanvinken opent het veld voor de maat of het aantal.
    </p>
    <div class="plan-picks" id="planForm">${kaarten}</div>`;

  verfVoetFormulier();
}

/** Voet van stap 1: teller + berekenknop.
 *
 * Bestaat de voet al, dan werken we hem in place bij: een klik op de knop
 * vuurt eerst `change` op het verlaten invoerveld, en zou de knop anders
 * vervangen vóór de klik aankomt.
 */
function verfVoetFormulier() {
  const n = [...keuze.values()].filter((k) => k.aan).length;
  const tekst = n ? `${n} element${n === 1 ? '' : 'en'} gekozen` : 'Nog niets gekozen';
  const voet = qs('#planFoot');
  const info = voet?.querySelector('.plan-foot-info');
  const knop = /** @type {HTMLButtonElement|null} */ (
    voet?.querySelector('[data-plan-actie="bereken"]'));
  if (info && knop) {
    info.textContent = tekst;
    knop.disabled = !n;
    return;
  }
  setStap(1, `
    <span class="plan-foot-info">${esc(tekst)}</span>
    <button type="button" class="btn btn-accent" data-plan-actie="bereken" ${n ? '' : 'disabled'}>
      Bereken mijn plan
    </button>`);
}

/** Vinkstatus → kaartstijl. */
function verfKaart(checkbox) {
  const kaart = checkbox.closest('.plan-pick');
  if (kaart) kaart.classList.toggle('is-aan', checkbox.checked);
}

function bewaarKeuze() {
  const form = qs('#planForm');
  if (!form) return;
  for (const rij of form.querySelectorAll('.plan-pick')) {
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
  // Aantal per soort per vorm: wat de server in de verdeling zette (bij
  // soortkeuze "een" start alles bij de gangbaarste soort); 0 = uit.
  soortAantal = new Map((plan.vormen || []).map((v) => {
    const verdeling = new Map((Array.isArray(v.soorten) ? v.soorten : [])
      .map((s) => [text(s.soort), Number(s.aantal) || 0]));
    const alle = (Array.isArray(v.alle_soorten) && v.alle_soorten.length
      ? v.alle_soorten.map(text) : [...verdeling.keys()]).filter(Boolean);
    return [v.id, new Map(alle.map((naam) => [naam, verdeling.get(naam) || 0]))];
  }));
  handmatig = new Set();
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

/** De soorten van een vorm met actuele aantallen, volgens de soortkeuze.

 * Zolang de keuze gelijk is aan wat de server rekende, gelden de
 * server-aantallen (die kunnen een bron-gedekte mixverhouding volgen);
 * zodra de gebruiker wisselt of weglaat, verdelen we gelijk (grootste rest),
 * precies zoals de server dat bij een `kies`-parameter ook doet.
 */
function actueleSoorten(v) {
  const aantallen = soortAantal.get(v.id) || new Map(
    (Array.isArray(v.soorten) ? v.soorten : [])
      .map((s) => [text(s.soort), Number(s.aantal) || 0]));
  return [...aantallen.entries()].map(([naam, aantal]) => ({
    naam,
    actief: aantal > 0,
    aantal,
  }));
}

function soortTegelHtml(vorm, s) {
  const latijn = (s.naam.match(/\(([^)]+)\)\s*$/) || [])[1] || s.naam;
  const slug = soortSlug(s.naam);
  const nederlands = s.naam.replace(/\s*\([^)]*\)\s*$/, '');
  const initialen = nederlands.split(/\s+/).slice(0, 2).map((w) => w[0] || '').join('').toUpperCase();
  const hoofd = isHoofdsoort(vorm, s.naam);
  const uitLabel = vorm.menging === 'aanvullend' && vorm.soortkeuze === 'een'
    ? 'klik voor bijmenging' : 'klik om mee te planten';

  const aantalHtml = s.actief
    ? `<span class="plan-soort-aantal">
         <button type="button" class="plan-stap-knop" data-plan-stap="-1"
                 aria-label="Eén minder">−</button>
         <strong>${s.aantal} ×</strong>
         <button type="button" class="plan-stap-knop" data-plan-stap="1"
                 aria-label="Eén meer">+</button>
       </span>`
    : `<span class="plan-soort-aantal is-uit">${esc(uitLabel)}</span>`;

  return `
    <label class="plan-soort${s.actief ? '' : ' uit'}${hoofd ? ' is-hoofd' : ''}"
           data-vorm="${esc(vorm.id)}" data-soort="${esc(s.naam)}">
      ${hoofd
        ? '<span class="plan-soort-hoofd">hoofdsoort</span>'
        : `<input type="checkbox" class="plan-soort-check" data-plan-soort
             ${s.actief ? 'checked' : ''}>`}
      <span class="plan-soort-foto" data-ini="${esc(initialen)}"><img
        src="/static/assets/soorten/${esc(slug)}.jpg" alt="" loading="lazy"
        onerror="this.remove()"></span>
      ${aantalHtml}
      <span class="plan-soort-naam">${esc(nederlands)}</span>
      <span class="plan-soort-latijn">${esc(latijn !== s.naam ? latijn : '')}</span>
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
  const besteld = new Map(); // soortnaam → totaal aantal over alle vormen
  const kaarten = vormen.map((v) => {
    const hoeveelheid = `${Number(v.hoeveelheid) % 1 ? Number(v.hoeveelheid).toFixed(1) : Number(v.hoeveelheid).toFixed(0)} ${esc(text(v.eenheid_label))}`;
    const radio = v.soortkeuze === 'een';
    let soortenHtml = '';
    let aantalChip = '';
    if (v.aantal_planten) {
      const soorten = actueleSoorten(v);
      const actiefTotaal = soorten.reduce((som, s) => som + (s.actief ? s.aantal : 0), 0);
      totaal += actiefTotaal;
      for (const s of soorten) {
        if (s.actief && s.aantal) besteld.set(s.naam, (besteld.get(s.naam) || 0) + s.aantal);
      }
      aantalChip = actiefTotaal
        ? `<span class="plan-aantal-chip">${actiefTotaal} planten</span>`
        : '<span class="plan-aantal-chip is-leeg">geen soorten aan</span>';

      // Wijkt de verdeling af van wat de server voorstelde, dan is er een
      // herstelknopje en staat het rekenadvies erbij.
      const server = new Map((Array.isArray(v.soorten) ? v.soorten : [])
        .map((s) => [text(s.soort), Number(s.aantal) || 0]));
      const afwijkend = soorten.some((s) => (server.get(s.naam) || 0) !== s.aantal);

      const aanvullend = v.soortkeuze === 'een' && v.menging === 'aanvullend';
      const hoofdnaam = aanvullend && Array.isArray(v.alle_soorten) && v.alle_soorten[0]
        ? text(v.alle_soorten[0]).replace(/\s*\([^)]*\)\s*$/, '').toLowerCase() : '';
      const hint = aanvullend
        ? `De ${hoofdnaam || 'hoofdsoort'} blijft de rij zelf; soorten die je aanzet komen er als bijmenging of ondergroei bíj en vervangen de hoofdsoort niet. Stel aantallen bij met − en +.`
        : v.soortkeuze === 'een'
          ? 'Traditiegetrouw stellen we één soort voor; zet je er meer aan, dan wisselen ze elkaar af in de rij. Stel aantallen bij met − en +.'
          : 'Klik soorten aan of uit; de aantallen verdelen zich opnieuw over de rest. Stel ze bij met − en +.';

      soortenHtml = `
        ${text(v.soortkeuze_toelichting) ? `<p class="plan-soortkeuze">${esc(text(v.soortkeuze_toelichting))}</p>` : ''}
        <div class="plan-soorten">${soorten.map((s) => soortTegelHtml(v, s)).join('')}</div>
        <p class="plan-note">${esc(hint)}${afwijkend
          ? ` <button type="button" class="plan-reset-knop" data-plan-reset="${esc(v.id)}">herstel verdeling</button>`
          : ''}</p>`;

      if (afwijkend && actiefTotaal !== Number(v.aantal_planten)) {
        aantalChip = `<span class="plan-aantal-chip">${actiefTotaal} planten
          <small>advies: ${Number(v.aantal_planten)}</small></span>`;
      }
    } else {
      aantalChip = '<span class="plan-aantal-chip is-advies">aanlegadvies</span>';
      if (text(v.soortkeuze_toelichting)) {
        soortenHtml = `<p class="plan-soortkeuze">${esc(text(v.soortkeuze_toelichting))}</p>`;
      }
    }

    const stappen = (Array.isArray(v.aanleg_stappen) ? v.aanleg_stappen : [])
      .map(text).filter(Boolean);
    const aanlegHtml = stappen.length
      ? `<div class="plan-kv">
           <span class="plan-kv-label">Aanleg</span>
           <ol class="plan-stappen-lijst">${stappen.map((st) => `<li>${esc(st)}</li>`).join('')}</ol>
         </div>`
      : '';

    const kvs = [
      ['Plantmateriaal', text(v.materiaal)],
      ['Wanneer planten', text(v.plantperiode)],
      ...(stappen.length ? [] : [['Aanleg', text(v.aanleg)]]),
      ['Beheer', text(v.beheer)],
    ].filter(([, waarde]) => waarde)
      .map(([label, waarde]) => `
        <div class="plan-kv">
          <span class="plan-kv-label">${esc(label)}</span>
          <span class="plan-kv-waarde">${esc(waarde)}</span>
        </div>`).join('');

    const links = (Array.isArray(v.meer_lezen) ? v.meer_lezen : [])
      .filter((l) => l && /^https:\/\//.test(text(l.url)))
      .map((l) => `<a href="${esc(text(l.url))}" target="_blank" rel="noopener">${esc(text(l.titel) || text(l.url))}</a>`);

    return `
      <article class="plan-result-card">
        <header class="plan-result-head">
          ${vormFotoHtml(v.id, 'plan-result-foto')}
          <div class="plan-result-koptekst">
            <h3 class="plan-result-title">${esc(text(v.vorm))}</h3>
            <p class="plan-result-sub">${hoeveelheid}</p>
          </div>
          ${aantalChip}
        </header>
        ${soortenHtml}
        ${kvs || aanlegHtml ? `<div class="plan-kvs">${kvs}${aanlegHtml}</div>` : ''}
        ${links.length ? `<p class="plan-links">Meer lezen: ${links.join(' · ')}</p>` : ''}
        ${text(v.bron) ? `<p class="plan-bron">Bron: ${esc(text(v.bron))}</p>` : ''}
      </article>`;
  }).join('');

  // Bestellijst: alle soorten over alle vormen bij elkaar opgeteld.
  const bestelRegels = [...besteld.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  const bestellijstHtml = bestelRegels.length
    ? `
      <section class="plan-bestel">
        <h3 class="plan-bestel-titel">Bestellijst — alles samen</h3>
        <ul class="plan-bestel-lijst">${bestelRegels.map(([naam, n]) => `
          <li><strong>${n} ×</strong> ${esc(naam)}</li>`).join('')}
        </ul>
        <p class="plan-bestel-totaal">Totaal: <strong>${totaal} planten</strong></p>
      </section>`
    : '';

  const plek = locatieKort();
  body.innerHTML = `
    <header class="plan-hero">
      <p class="plan-hero-kicker">Jouw beplantingsplan${plek ? ` · ${esc(plek)}` : ''}</p>
      <p class="plan-hero-getal">${totaal ? `${totaal} <span>planten</span>` : 'Aanlegadvies'}</p>
      <p class="plan-hero-sub">${vormen.length} element${vormen.length === 1 ? '' : 'en'} ·
        pas hieronder je soorten aan of reken met andere maten.</p>
    </header>
    ${kaarten}
    ${bestellijstHtml}
    <p class="plan-note">${esc(text(plan.disclaimer))}</p>
    <p class="plan-note">
      Het erfadvies-rapport (PDF) bundelt alles: jouw plek, het
      landschapsverhaal, de wortelruimte, dit beplantingsplan — met jouw
      soortkeuze — en de passende soortenlijst.
    </p>`;

  setStap(2, `
    <button type="button" class="btn btn-quiet" data-plan-actie="terug">← Aanpassen</button>
    <span class="plan-foot-ruimte"></span>
    <button type="button" class="btn btn-quiet" data-plan-actie="kopieer">Kopieer</button>
    <button type="button" class="btn btn-quiet" data-plan-actie="download">Download (.md)</button>
    <button type="button" class="btn btn-accent" data-plan-actie="pdf">Erfadvies-rapport (PDF)</button>`);

  // Totaal in de voet van het paneel bijwerken kan hier niet misgaan: de
  // chips in de kaartkoppen zijn al geschilderd met dezelfde telling.
}

/** Is deze soort de hoofdsoort van een aanvullend gemengde vorm (elzensingel)? */
function isHoofdsoort(vorm, soort) {
  if (!vorm || vorm.soortkeuze !== 'een' || vorm.menging !== 'aanvullend') return false;
  const alle = Array.isArray(vorm.alle_soorten) ? vorm.alle_soorten.map(text) : [];
  return alle.length > 0 && alle[0] === soort;
}

function bijSoortToggle(doel) {
  const tegel = doel.closest('.plan-soort');
  const vormId = tegel?.getAttribute('data-vorm') || '';
  const soort = tegel?.getAttribute('data-soort') || '';
  if (!vormId || !soort) return;
  const vorm = (laatstePlan?.vormen || []).find((v) => v.id === vormId);
  const aantallen = soortAantal.get(vormId);
  if (!vorm || !aantallen) return;

  const aan = /** @type {HTMLInputElement} */ (doel).checked;
  const advies = Number(vorm.aantal_planten) || 0;

  if (isHoofdsoort(vorm, soort)) {
    // De hoofdsoort ís het element (zonder els geen elzensingel): altijd aan.
    /** @type {HTMLInputElement} */ (doel).checked = true;
    if ((aantallen.get(soort) || 0) < 1) aantallen.set(soort, advies || 1);
    renderResultaat();
    return;
  }

  if (vorm.menging === 'aanvullend' && vorm.soortkeuze === 'een') {
    // Bijmenging komt bóven op de hoofdsoort en verdringt die niet.
    aantallen.set(soort, aan ? Math.max(1, Math.round(advies / 10)) : 0);
  } else if (handmatig.has(vormId)) {
    // Handmatige modus: raak de andere aantallen niet aan.
    if (aan) {
      const actieven = [...aantallen.values()].filter((n) => n > 0).length;
      aantallen.set(soort, Math.max(1, Math.round((advies || 1) / (actieven + 1))));
    } else {
      aantallen.set(soort, 0);
    }
  } else {
    // Automatische modus: verdeel het advies gelijk over de actieve soorten.
    if (aan) aantallen.set(soort, 1);
    else aantallen.set(soort, 0);
    const actief = [...aantallen.entries()].filter(([, n]) => n > 0).map(([n]) => n);
    const nieuw = verdeel(advies, actief);
    for (const naam of aantallen.keys()) aantallen.set(naam, nieuw.get(naam) || 0);
  }
  renderResultaat();
}

/** Plus- of minknopje op een soorttegel: stel het aantal met de hand bij. */
function bijSoortStap(knop) {
  const tegel = knop.closest('.plan-soort');
  const vormId = tegel?.getAttribute('data-vorm') || '';
  const soort = tegel?.getAttribute('data-soort') || '';
  const delta = Number(knop.getAttribute('data-plan-stap')) || 0;
  const vorm = (laatstePlan?.vormen || []).find((v) => v.id === vormId);
  const aantallen = soortAantal.get(vormId);
  if (!vorm || !aantallen || !delta) return;

  const minimum = isHoofdsoort(vorm, soort) ? 1 : 0;
  const nieuw = Math.max(minimum, (aantallen.get(soort) || 0) + delta);
  aantallen.set(soort, nieuw);
  // Vanaf nu niet meer automatisch herverdelen voor deze vorm.
  if (vorm.menging !== 'aanvullend') handmatig.add(vormId);
  renderResultaat();
}

/** Herstelknopje: terug naar de verdeling zoals de server die voorstelde. */
function herstelVerdeling(vormId) {
  const vorm = (laatstePlan?.vormen || []).find((v) => v.id === vormId);
  const aantallen = soortAantal.get(vormId);
  if (!vorm || !aantallen) return;
  const server = new Map((Array.isArray(vorm.soorten) ? vorm.soorten : [])
    .map((s) => [text(s.soort), Number(s.aantal) || 0]));
  for (const naam of aantallen.keys()) aantallen.set(naam, server.get(naam) || 0);
  handmatig.delete(vormId);
  renderResultaat();
}

/* ───────────────────────── acties in de voet ───────────────────────── */

async function kopieerPlan() {
  try {
    await navigator.clipboard.writeText(bouwPlanTekst());
    toast('Plan gekopieerd.');
  } catch (err) {
    toast('Kopiëren lukte niet; gebruik Download.');
  }
}

function downloadPlan() {
  const blob = new Blob([bouwPlanTekst()], { type: 'text/markdown;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'beplantingsplan.md';
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 2000);
}

function openPdf() {
  const loc = context?.locatie || {};
  const params = huidigePlanParams();
  if (!Number.isFinite(loc.lat) || !Number.isFinite(loc.lon) || !params) {
    toast('Geen locatie bekend voor het rapport.');
    return;
  }
  params.set('lat', String(loc.lat));
  params.set('lon', String(loc.lon));
  window.open(`/advies/pdf?${params.toString()}`, '_blank', 'noopener');
}

/** Korte plekvermelding voor de hero (gemeente, provincie). */
function locatieKort() {
  const prov = context?.provincie;
  if (!prov || typeof prov !== 'object') return '';
  return [text(prov.gemeente), text(prov.naam)].filter(Boolean).join(', ');
}

/* ───────────────────────── plan als tekst (met jouw soortkeuze) ───────────────────────── */

function bouwPlanTekst() {
  const plan = laatstePlan || {};
  const regels = ['# Jouw beplantingsplan', ''];
  let totaal = 0;
  const besteld = new Map();
  for (const v of plan.vormen || []) {
    const h = Number(v.hoeveelheid);
    const getal = Number.isFinite(h) ? (h % 1 ? h.toFixed(1) : h.toFixed(0)) : text(v.hoeveelheid);
    regels.push(`## ${text(v.vorm)} — ${getal} ${text(v.eenheid_label)}`, '');
    if (text(v.soortkeuze_toelichting)) regels.push(text(v.soortkeuze_toelichting), '');
    if (v.aantal_planten) {
      const soorten = actueleSoorten(v).filter((s) => s.actief && s.aantal > 0);
      const som = soorten.reduce((acc, s) => acc + s.aantal, 0);
      totaal += som;
      const advies = som !== Number(v.aantal_planten)
        ? ` (advies: ${Number(v.aantal_planten)})` : '';
      regels.push(`**Benodigde planten:** ${som}${advies}`, '');
      for (const s of soorten) {
        regels.push(`- ${s.naam}: ${s.aantal}`);
        besteld.set(s.naam, (besteld.get(s.naam) || 0) + s.aantal);
      }
      regels.push('');
    }
    if (text(v.materiaal)) regels.push(`**Plantmateriaal:** ${text(v.materiaal)}`, '');
    if (text(v.plantperiode)) regels.push(`**Wanneer planten:** ${text(v.plantperiode)}`, '');
    const stappen = (Array.isArray(v.aanleg_stappen) ? v.aanleg_stappen : []).map(text).filter(Boolean);
    if (stappen.length) {
      regels.push('**Aanleg, stap voor stap:**', '');
      stappen.forEach((st, i) => regels.push(`${i + 1}. ${st}`));
      regels.push('');
    } else if (text(v.aanleg)) {
      regels.push(`**Aanleg:** ${text(v.aanleg)}`, '');
    }
    if (text(v.beheer)) regels.push(`**Beheer:** ${text(v.beheer)}`, '');
    const links = (Array.isArray(v.meer_lezen) ? v.meer_lezen : [])
      .filter((l) => l && /^https:\/\//.test(text(l.url)))
      .map((l) => `[${text(l.titel) || text(l.url)}](${text(l.url)})`);
    if (links.length) regels.push(`Meer lezen: ${links.join(' · ')}`, '');
    if (text(v.bron)) regels.push(`*Bron: ${text(v.bron)}*`, '');
  }
  if (besteld.size) {
    regels.push('## Bestellijst (alles samen)', '');
    for (const [naam, n] of [...besteld.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))) {
      regels.push(`- ${n} × ${naam}`);
    }
    regels.push('');
  }
  if (totaal) regels.push(`**Totaal benodigde planten: ${totaal}**`, '');
  if (text(plan.disclaimer)) regels.push(text(plan.disclaimer), '');
  return regels.join('\n');
}
