"use strict";
const TABS = [["start", "Gegevens"], ["regels", "Regels"], ["indeling", "Indeling"], ["publiceren", "Publiceren"]];
const VELDEN = [["doet_taken", "Doet taken"], ["tafelen", "Mag tafelen"], ["fluiten", "Mag fluiten bij"],
  ["voorkeur", "Voorkeur"], ["eigen_tafelen", "Tafelen bij eigen wedstrijd"]];
const HERKOMST = {team: "team", excel: "Excel", eigen: "zelf aangepast", app: "in de app toegevoegd"};
let S = null, tab = "start", wisselBron = null, openLid = null, weergave = "alle", uitgesloten = new Set(), kort = false;
let bewerkWed = null, toonWedstrijden = false;

const $ = s => document.querySelector(s);
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const datum = d => new Date(d + "T12:00").toLocaleDateString("nl-NL", {weekday: "long", day: "numeric", month: "long", year: "numeric"});
const getal = n => n.toLocaleString("nl-NL");

function melding(tekst, bezig) {
  const m = $("#melding");
  m.hidden = !tekst;
  m.className = bezig ? "bezig" : "";
  m.textContent = tekst || "";
}

async function api(pad, body, bezig) {
  melding(bezig, true);
  document.body.dataset.bezig = "1";
  try {
    const opties = body === undefined ? {} : {method: "POST", headers: {"X-Taken": "1"}, body};
    if (body !== undefined && !(body instanceof FormData)) {
      opties.headers["Content-Type"] = "application/json";
      opties.body = JSON.stringify(body);
    }
    const r = await fetch(pad, opties);
    const d = await r.json().catch(() => ({fout: "Onverwacht antwoord van de app"}));
    if (!r.ok) throw new Error(d.fout || r.statusText);
    melding("");
    return d;
  } catch (e) {
    melding(e.message);
    throw e;
  } finally {
    delete document.body.dataset.bezig;
  }
}

async function actie(pad, body, bezig) {
  S = await api(pad, body, bezig);
  teken();
  return S.resultaat;
}

function teken() {
  $("#titel").textContent = `Takenindeling ${S.vereniging}`;
  $("#tabs").innerHTML = TABS.map(([id, naam]) =>
    `<button data-tab="${id}" class="${id === tab ? "actief" : ""}">${naam}</button>`).join("");
  $("#inhoud").innerHTML = {start: tekenStart, regels: tekenRegels, indeling: tekenIndeling, publiceren: tekenPubliceren}[tab]();
}

/* ---------- gegevens ---------- */
function tekenWedstrijden() {
  const rij = w => {
    const nu = w.id === bewerkWed;
    const dag = nu ? `<input type="date" name="datum" form="wedform" required value="${esc(w.datum)}" min="${esc(S.periode.start)}" max="${esc(S.periode.eind)}">` : esc(w.datum);
    const tijd = nu ? `<input type="time" name="tijd" form="wedform" required value="${esc(w.tijd)}">`
      : w.tijd === "00:00" ? '<span class="fout">onbekend</span>' : esc(w.tijd);
    const knoppen = nu ? `<button class="hoofd" form="wedform">Opslaan</button> <button data-wedstop>Annuleren</button>`
      : w.status === "Final" ? "" : `<button data-wedwijzig="${esc(w.id)}">Wijzig</button>`;
    return `<tr><td>${dag}</td><td>${tijd}</td><td>${w.thuis ? "thuis" : "uit"}</td><td>${esc(w.team)}</td><td>${esc(w.tegenstander)}</td><td>${esc(w.thuis ? w.veld : "")}</td>
      <td>${esc(w.status)}${w.aangepast ? ' <span class="label eigen">aangepast</span>' : ""}</td><td>${knoppen}</td></tr>`;
  };
  return `<details id="wedstrijdlijst" ${toonWedstrijden ? "open" : ""}><summary>Alle wedstrijden (datum en tijd aanpassen)</summary>
    <form id="wedform"></form>
    <table><tr><th>Datum</th><th>Tijd</th><th></th><th>Team</th><th>Tegenstander</th><th>Veld</th><th>Status</th><th></th></tr>${S.wedstrijden.map(rij).join("")}</table></details>`;
}

function bevindingen() {
  if (!S.ledenbestand && !S.leden.length) return "";
  if (!S.bevindingen.length) return `<p class="goed">Niets bijzonders gevonden in de ledenlijst.</p>`;
  return `<table><tr><th>Ernst</th><th>Regel</th><th>Naam</th><th>Uitleg</th></tr>` + S.bevindingen.map(b =>
    `<tr><td><span class="label ${b.ernst === "fout" ? "fout" : ""}">${b.ernst}</span></td><td>${b.regel ?? (b.bron === "app" ? "in de app toegevoegd" : "")}</td><td>${esc(b.naam)}</td><td>${esc(b.uitleg)}</td></tr>`).join("") + `</table>`;
}

function tekenStart() {
  const p = S.periode, vandaag = new Date().toISOString().slice(0, 10);
  const thuis = S.wedstrijden.filter(w => w.thuis).length;
  const fouten = S.bevindingen.filter(b => b.ernst === "fout").length;
  return `<section><h2>1. Wedstrijden</h2>
    <form id="periode" class="rij">
      <label>Van <input type="date" name="start" required value="${esc(p.start || vandaag)}"></label>
      <label>t/m <input type="date" name="eind" required value="${esc(p.eind || "")}"></label>
      <button class="hoofd">Wedstrijden ophalen</button>
    </form>
    ${p.opgehaald ? `<p class="zacht">${S.wedstrijden.length} wedstrijden (${thuis} thuis), opgehaald ${esc(p.opgehaald)}.</p>` : ""}
    ${S.meldingen.map(m => `<p class="fout">${esc(m.tekst)}${m.vervallen.length ? "<br>Voldoet niet meer: " + esc(m.vervallen.join("; ")) : ""}</p>`).join("")}
    ${S.wedstrijd_meldingen.map(m => `<p class="fout">${esc(m.tekst)} <button data-wedherstel="${esc(m.id)}">Terugzetten</button></p>`).join("")}
    ${S.wedstrijden.filter(w => w.aangepast).map(w => `<p class="aangepast"><span class="label eigen">aangepast</span> ${esc(w.team)}: ${esc(w.datum)} ${esc(w.tijd)}
      <span class="zacht">(was ${esc(w.aangepast.datum)} ${esc(w.aangepast.tijd)})</span> <button data-wedherstel="${esc(w.id)}">Terugzetten</button></p>`).join("")}
    ${S.wedstrijden.length ? tekenWedstrijden() : ""}
  </section>
  <section><h2>2. Ledenlijst</h2>
    <form id="leden" class="rij"><input type="file" name="bestand" accept=".xlsx" required><button class="hoofd">Inlezen</button></form>
    ${S.ledenbestand ? `<p class="zacht">${esc(S.ledenbestand)}: ${Object.entries(S.per_team).map(([t, n]) => `${esc(t)} ${n.taken}/${n.leden}`).join(" · ")} (met taken / leden)</p>` : ""}
    ${S.leden_meldingen.length ? `<p class="fout">Deze toewijzingen voldoen niet meer:<br>${S.leden_meldingen.map(esc).join("<br>")}</p>` : ""}
    ${S.leden_info.map(m => `<p class="zacht">${esc(m)}</p>`).join("")}
    ${bevindingen()}
  </section>
  <section><h2>3. Voorstel</h2>
    ${fouten ? `<p class="fout">Los eerst ${fouten} fout(en) in de ledenlijst op en lees het bestand opnieuw in.</p>` : ""}
    <button class="hoofd" id="maak" ${fouten || !S.leden.length || !S.wedstrijden.length ? "disabled" : ""}>${S.voorstel ? "Opnieuw indelen" : "Maak voorstel"}</button>
    <span class="zacht">Rekenen kan ongeveer anderhalve minuut duren.</span>
  </section>`;
}

/* ---------- regels ---------- */
function invoer(veld, waarde, kenmerk) {
  if (veld === "fluiten") return S.teams.map(t =>
    `<label><input type="checkbox" ${kenmerk} data-veld="fluiten" value="${esc(t.sleutel)}" ${waarde.includes(t.sleutel) ? "checked" : ""}> ${esc(t.naam)}</label>`).join(" ");
  if (veld === "voorkeur") return `<select ${kenmerk} data-veld="voorkeur">${["fluiten", "tafelen", "geen"].map(o =>
    `<option ${o === waarde ? "selected" : ""}>${o}</option>`).join("")}</select>`;
  return `<input type="checkbox" ${kenmerk} data-veld="${veld}" ${waarde ? "checked" : ""}>`;
}

function tekenLid(l) {
  const rij = (titel, inhoud, veld) => `<tr><th>${titel}</th><td>${inhoud}</td><td><span class="label ${l.herkomst[veld] === "eigen" ? "eigen" : ""}">${HERKOMST[l.herkomst[veld]]}</span>
    ${l.herkomst[veld] === "eigen" ? `<button data-terug="${veld}" data-lid="${esc(l.sleutel)}">Terugzetten</button>` : ""}</td></tr>`;
  return `<table>${VELDEN.map(([v, t]) => rij(t, invoer(v, l.regels[v], `data-lid="${esc(l.sleutel)}"`), v)).join("")}
    ${rij("Bezet bij wedstrijden van", S.teams.map(t => `<label><input type="checkbox" data-lid="${esc(l.sleutel)}" data-veld="bezet" value="${esc(t.sleutel)}" ${l.regels.bezet.includes(t.sleutel) ? "checked" : ""}> ${esc(t.naam)}</label>`).join(" "), "bezet")}</table>
    ${l.bron === "app" ? `<p><button data-verwijder="${esc(l.sleutel)}">Lid verwijderen</button></p>` : ""}`;
}

const UITZONDERBAAR = [...VELDEN, ["bezet", "Bezet bij wedstrijden van"]];
const teamnaam = k => (S.teams.find(t => t.sleutel === k) || {naam: k}).naam;
const uitzonderingen = l => UITZONDERBAAR.filter(([v]) => l.herkomst[v] !== "team");

// jong naar oud, daarbinnen op naam; onbekende teams achteraan
function gesorteerd(leden) {
  const rang = l => {
    const i = S.teams.findIndex(t => t.sleutel === l.team_sleutel);
    return i < 0 ? S.teams.length : i;
  };
  return [...leden].sort((a, b) => rang(a) - rang(b) || a.team.localeCompare(b.team, "nl") || a.naam.localeCompare(b.naam, "nl"));
}

function waardeTekst(veld, waarde) {
  if (veld === "fluiten" || veld === "bezet") return waarde.map(teamnaam).join(", ") || "geen";
  if (veld === "voorkeur") return waarde;
  return waarde ? "ja" : "nee";
}

function tekenOverzicht() {
  if (!S.leden.length) return `<p>Er zijn nog geen leden. Lees een ledenlijst in of voeg een lid toe.</p>`;
  const bijzonder = S.leden.filter(l => uitzonderingen(l).length);
  const alleen = weergave === "uitzonderingen";
  const leden = gesorteerd(alleen ? bijzonder : S.leden);
  const knop = (id, titel) => `<button data-weergave="${id}" class="${weergave === id ? "actief" : ""}" aria-pressed="${weergave === id}">${titel}</button>`;
  const koppen = alleen ? ["Naam", "Team", "Uitzonderingen"] : ["Naam", "Team", "Doet taken", "Mag tafelen", "Mag fluiten bij", "Voorkeur"];
  const rij = l => {
    const naam = `<button class="lid" data-openlid="${esc(l.sleutel)}" aria-expanded="${l.sleutel === openLid}">${esc(l.naam)}</button>${
      l.bron === "app" ? ' <span class="label">in de app toegevoegd</span>' : ""}`;
    const cellen = alleen
      ? [uitzonderingen(l).map(([v, titel]) => `<div>${titel}: <strong>${esc(waardeTekst(v, l.regels[v]))}</strong> <span class="label ${l.herkomst[v] === "eigen" ? "eigen" : ""}">${HERKOMST[l.herkomst[v]]}</span></div>`).join("")]
      : ["doet_taken", "tafelen", "fluiten", "voorkeur"].map(v => esc(waardeTekst(v, l.regels[v])));
    return `<tr><td>${naam}</td><td>${esc(l.team)}</td>${cellen.map(c => `<td>${c}</td>`).join("")}</tr>`
      + (l.sleutel === openLid ? `<tr class="detail"><td colspan="${koppen.length}">${tekenLid(l)}</td></tr>` : "");
  };
  return `<div class="rij">${knop("alle", `Alle leden (${S.leden.length})`)}${knop("uitzonderingen", `Met uitzonderingen (${bijzonder.length})`)}</div>
    ${leden.length ? `<table id="ledenoverzicht"><tr>${koppen.map(k => `<th>${k}</th>`).join("")}</tr>${leden.map(rij).join("")}</table>`
      : "<p>Er zijn geen uitzonderingen.</p>"}`;
}

function tekenNieuwLid() {
  const opties = S.teams.map(t => `<option value="${esc(t.sleutel)}">${esc(t.naam)}</option>`).join("");
  return `<details><summary>Lid toevoegen</summary>
    <form id="nieuwlid" class="rij">
      <label>Naam <input name="naam" required maxlength="100" autocomplete="off"></label>
      <label>Team <select name="team" required><option value="">Kies…</option>${opties}</select></label>
      <label>Bankspeler bij <select name="bank"><option value="">geen</option>${opties}</select></label>
      <label><input type="checkbox" name="taken" checked> Doet taken</label>
      <label>Eerdere beurten <input type="number" name="eerdere" min="0" step="0.5" value="0"></label>
      <button class="hoofd">Toevoegen</button>
    </form>
    <p class="zacht">Met 0 eerdere beurten krijgt een nieuw lid als eerste taken. Vul halverwege het seizoen een vergelijkbaar aantal in als de rest. Het Excel-bestand verandert niet.</p></details>`;
}

const ZWAARTE = [["geen_thuiswedstrijd", "Geen eigen thuiswedstrijd die dag"],
  ["niet_aansluitend", "Wel thuiswedstrijd, taak niet aansluitend"], ["ouder_team", "Fluiten bij een ouder team"]];

function tekenZwaarte() {
  const cel = (soort, veld) => veld in S.zwaarte[soort]
    ? `<select data-zw="${soort}" data-zwveld="${veld}" aria-label="${soort === "F" ? "Fluiten" : "Tafelen"}: ${veld}">${[1, 1.5, 2, 2.5, 3].map(z =>
      `<option value="${z}" ${z === S.zwaarte[soort][veld] ? "selected" : ""}>${getal(z)}</option>`).join("")}</select>`
    : "–";
  const plaats = S.prioriteiten.findIndex(p => p.id === "eerlijk");
  const uitleg = S.prioriteiten[plaats].aan
    ? `<p class="zacht">De zwaarte telt mee via de prioriteit "${esc(S.prioriteiten[plaats].naam)}", nu op plaats ${plaats + 1}. Zet die hoger als je er meer van wilt merken.</p>`
    : `<p class="fout">De prioriteit "${esc(S.prioriteiten[plaats].naam)}" staat uit, dus de zwaarte verandert de indeling nu niet.</p>`;
  return `<section id="zwaarte"><h2>Zwaarte van taken</h2>${uitleg}
    <table><tr><th>Zwaarte van de taak bij</th><th>Fluiten</th><th>Tafelen</th></tr><tr><th>Een gewone taak</th><td>1</td><td>1</td></tr>${
      ZWAARTE.map(([v, t]) => `<tr><th>${t}</th><td>${cel("F", v)}</td><td>${cel("T", v)}</td></tr>`).join("")}</table>
    <p class="zacht">Gelden twee situaties tegelijk, dan tellen de extra's op, tot hoogstens 3. Aansluitend is: hooguit ${S.aansluitend_minuten} minuten tussen de taak en de eigen thuiswedstrijd. Definitieve speeldagen houden hun punten.</p>
    <div class="rij"><button data-zwherstel ${S.zwaarte_aangepast ? "" : "disabled"}>Terug naar beginwaarden</button>
    ${S.voorstel?.verouderd_door.includes("zwaarte") ? '<span class="fout">Het voorstel is met een andere zwaarte gemaakt; deel opnieuw in op het tabblad Indeling.</span>' : ""}</div></section>`;
}

function tekenRegels() {
  return `<section><h2>Regels per team</h2><p class="zacht">De standaard voor elk lid van het team.</p>
    <table><tr><th>Team</th>${VELDEN.map(([, t]) => `<th>${t}</th>`).join("")}</tr>
    ${S.teams.map(t => `<tr><th>${esc(t.naam)}</th>${VELDEN.map(([v]) => `<td>${invoer(v, t.regels[v], `data-team="${esc(t.sleutel)}"`)}</td>`).join("")}</tr>`).join("")}</table></section>
  ${tekenZwaarte()}
  <section><h2>Leden</h2>
    <p class="zacht">Klik op een naam om de regels te bekijken of aan te passen. Een eigen aanpassing gaat voor Excel, Excel gaat voor het team.</p>
    ${tekenNieuwLid()}${tekenOverzicht()}
  </section>`;
}

/* ---------- indeling ---------- */
function tekenPlek(p, vergrendeld) {
  const open = !p.lid;
  const uitleg = Object.entries(p.opbouw).map(([k, v]) => `${k} ${getal(v / 100)}`).join(" + ");
  return `<div class="plek ${open ? "open" : ""} ${p.afwijkingen.length ? "afwijkt" : ""}">
    <button class="naam ${wisselBron === p.id ? "gekozen" : ""}" data-plek="${esc(p.id)}" title="${esc(uitleg)}" ${vergrendeld ? "disabled" : ""}>${open ? "Open plek" : esc(p.naam)}${p.punten ? ` <span class="zacht">${getal(p.punten / 100)} pt</span>` : ""}</button>
    ${vergrendeld || open ? "" : `<button class="vast ${p.vast ? "aan" : ""}" data-vast="${esc(p.id)}" title="Vastzetten bij opnieuw indelen">${p.vast ? "vast" : "los"}</button>
    <button data-wissel="${esc(p.id)}" title="Omwisselen met een andere plek">⇄</button>`}
  </div>
  ${p.afwijkingen.length ? `<div class="reden">Wijkt af: ${esc(p.afwijkingen.join(", "))}</div>` : ""}
  ${open && p.open_reden ? `<div class="reden">${esc(p.open_reden)}</div>` : ""}`;
}

function tekenDag(dag) {
  const vergrendeld = S.definitief.includes(dag);
  const plekken = S.plekken.filter(p => p.datum === dag);
  const ids = [...new Set(plekken.map(p => p.wedstrijd))];
  const open = plekken.filter(p => !p.lid).length, af = plekken.filter(p => p.afwijkingen.length).length;
  return `<section data-dag="${dag}"><div class="rij"><h2>${datum(dag)}</h2>
    ${open ? `<span class="label fout">${open} open</span>` : ""}${af ? `<span class="label fout">${af} afwijking(en)</span>` : ""}
    ${vergrendeld ? `<span class="label">definitief</span> <button data-heropen="${dag}">Heropenen</button>` : ""}</div>
    ${ids.map(id => {
      const w = S.wedstrijden.find(w => w.id === id) || {tijd: plekken.find(p => p.wedstrijd === id).tijd, team: "?", veld: "", tegenstander: ""};
      return `<div class="wedstrijd"><div><strong>${w.tijd === "00:00" ? "tijd onbekend" : esc(w.tijd)}</strong>${w.aangepast ? ` <span class="label eigen" title="was ${esc(w.aangepast.datum)} ${esc(w.aangepast.tijd)}">aangepast</span>` : ""}<br>${esc(w.team)}<br><span class="zacht">${esc(w.veld)}</span></div>
        ${[["F", "Scheidsrechters"], ["T", "Tafel"]].map(([soort, titel]) => `<div><strong>${titel}</strong>${plekken.filter(p => p.wedstrijd === id && p.soort === soort).map(p => tekenPlek(p, vergrendeld)).join("")}</div>`).join("")}</div>`;
    }).join("")}</section>`;
}

const openDagen = () => [...new Set(S.plekken.map(p => p.datum))].filter(d => !S.definitief.includes(d));

function tekenDefinitief() {
  const n = openDagen().length;
  return `<section class="rij"><button class="hoofd" id="alles" ${n ? "" : "disabled"}>Alles definitief maken</button>
    <span class="${n ? "zacht" : "goed"}">${n ? `${n} speeldag(en) nog niet definitief.` : "Alle speeldagen zijn definitief."}</span></section>`;
}

function tekenVergelijking() {
  const v = S.vergelijking;
  if (!v) return "";
  const rij = (t, k) => `<tr><th>${t}</th><td>${getal(v.vorig[k])}</td><td>${getal(v.nieuw[k])}</td></tr>`;
  return `<section id="vergelijking"><h2>Welk voorstel houd je?</h2><p class="zacht">${v.gewijzigd} toewijzingen zijn anders. Hieronder staat het nieuwe voorstel.</p>
    <table><tr><th></th><th>Vorig</th><th>Nieuw</th></tr>${rij("Open plekken", "open")}${rij("Laagste punten", "laagste")}${rij("Hoogste punten", "hoogste")}${rij("Aansluitende taken", "aansluitend")}</table>
    <div class="rij"><button class="hoofd" data-keuze="nieuw">Nieuwe houden</button><button data-keuze="vorig">Vorige terugzetten</button></div></section>`;
}

function tekenIndeling() {
  const prio = `<section><h2>Prioriteiten</h2><p class="zacht">Bovenaan weegt het zwaarst. De regels en zo min mogelijk open plekken gaan altijd voor.</p>
    <table>${S.prioriteiten.map((p, i) => `<tr><td>${i + 1}.</td><td><label><input type="checkbox" data-aan="${p.id}" ${p.aan ? "checked" : ""}> ${esc(p.naam)}</label></td>
      <td><button data-omhoog="${i}" ${i ? "" : "disabled"}>↑</button> <button data-omlaag="${i}" ${i < S.prioriteiten.length - 1 ? "" : "disabled"}>↓</button></td></tr>`).join("")}</table>
    <div class="rij"><button class="hoofd" id="maak">${S.voorstel ? "Opnieuw indelen" : "Maak voorstel"}</button>
    <button id="ongedaan" ${S.kan_ongedaan ? "" : "disabled"}>Ongedaan maken</button>
    ${S.voorstel?.verouderd ? `<span class="fout">Sinds dit voorstel gewijzigd: ${esc(S.voorstel.verouderd_door.join(", "))}. Deel opnieuw in om dat mee te nemen.</span>` : ""}
    ${S.voorstel && !S.voorstel.optimaal ? '<span class="fout">Mogelijk niet optimaal (rekenlimiet bereikt).</span>' : ""}</div></section>`;
  if (!S.voorstel) return prio + `<section>Er is nog geen voorstel.</section>`;
  const dagen = [...new Set(S.plekken.map(p => p.datum))];
  const teams = [...new Set(S.overzicht.map(r => r.team))];
  return prio + tekenVergelijking() + (wisselBron ? `<section class="fout">Klik op de plek waarmee je wilt wisselen. <button id="stopwissel">Annuleren</button></section>` : "")
    + tekenDefinitief() + dagen.map(tekenDag).join("")
    + `<section id="overzicht"><h2>Punten per lid</h2>${teams.map(t => `<h3>${esc(t)}</h3><table><tr><th>Naam</th><th>Fluiten</th><th>Tafelen</th><th>Beginstand</th><th>Totaal</th></tr>${
      S.overzicht.filter(r => r.team === t).map(r => `<tr><td>${esc(r.naam)}</td><td>${r.fluiten}</td><td>${r.tafelen}</td><td>${getal(r.beginstand)}</td><td><strong>${getal(r.totaal)}</strong></td></tr>`).join("")}</table>`).join("")}</section>`;
}

async function openKiezer(plek) {
  const lijst = await api("/api/keuzelijst?plek=" + encodeURIComponent(plek));
  const rij = r => `<tr class="kan" data-kies="${esc(r.sleutel)}"><td>${esc(r.naam)}</td><td>${esc(r.team)}</td><td>${getal(r.punten)} pt</td><td class="fout">${esc(r.redenen.join(", "))}</td></tr>`;
  const k = $("#kiezer");
  k.dataset.plek = plek;
  k.innerHTML = `<div class="rij"><h2>Kies een lid</h2><button data-kies="">Plek leegmaken</button><button data-sluit>Sluiten</button></div>
    <h3>Mag volgens de regels</h3><table>${lijst.filter(r => !r.redenen.length).map(rij).join("") || "<tr><td>Niemand</td></tr>"}</table>
    <h3>Mag niet volgens de regels</h3><table>${lijst.filter(r => r.redenen.length).map(rij).join("")}</table>`;
  k.showModal();
}

/* ---------- publiceren ---------- */
function tekenPubliceren() {
  const open = openDagen();
  // alles is vooraf gekozen; alleen wat de gebruiker uitvinkt valt weg
  const gekozen = S.definitief.filter(d => !uitgesloten.has(d));
  const vraag = `dagen=${gekozen.join(",")}&kort=${kort ? 1 : 0}`;
  const pdf = (soort, naam) => `<a class="knop" href="/publicatie/${soort}?${vraag}" target="_blank" rel="noopener">${naam}</a>`;
  return `<section><h2>Publiceren</h2>
    ${S.definitief.length ? `<p>Kies de definitieve speeldagen.</p>
      ${S.definitief.map(d => `<label><input type="checkbox" data-pubdag="${d}" ${uitgesloten.has(d) ? "" : "checked"}> ${datum(d)}</label> <button data-heropen="${d}">Heropenen</button><br>`).join("")}
      <p><label><input type="checkbox" id="kort" ${kort ? "checked" : ""}> Alleen voornaam en eerste letter van de achternaam</label></p>
      <div class="rij">${gekozen.length ? pdf("afdruk", "PDF per speelronde") + pdf("totaal", "PDF totaaloverzicht") : '<span class="zacht">Kies minstens één speeldag.</span>'}</div>`
      : "<p>Nog geen definitieve speeldag.</p>"}
    ${open.length ? `<p class="zacht">Niet te publiceren zolang niet definitief: ${open.map(datum).join("; ")}.</p>` : ""}
    <p class="zacht">De app zet niets online; bestanden komen alleen op deze computer.</p></section>
  <section><div class="voorbeelden">${gekozen.map(d => `<figure><img src="/publicatie/${d}.svg?kort=${kort ? 1 : 0}" alt="Overzicht ${d}">
    <figcaption><button data-png="${d}">Afbeelding opslaan (PNG)</button></figcaption></figure>`).join("")}</div></section>`;
}

async function maakPng(dag) {
  const tekst = await (await fetch(`/publicatie/${dag}.svg?kort=${kort ? 1 : 0}`)).text();
  const url = URL.createObjectURL(new Blob([tekst], {type: "image/svg+xml"}));
  const beeld = new Image();
  await new Promise((ok, nok) => { beeld.onload = ok; beeld.onerror = nok; beeld.src = url; });
  const doek = document.createElement("canvas");
  doek.width = 1240;
  doek.height = 1754;
  doek.getContext("2d").drawImage(beeld, 0, 0);
  URL.revokeObjectURL(url);
  const a = document.createElement("a");
  a.href = doek.toDataURL("image/png");
  a.download = `taken-${dag}.png`;
  a.click();
}

/* ---------- gebeurtenissen ---------- */
function vraagVerwijderen(sleutel) {
  const l = S.leden.find(l => l.sleutel === sleutel), v = $("#bevestig");
  v.innerHTML = `<h2>${esc(l.naam)} verwijderen?</h2><p>Ook de eigen aanpassingen van dit lid verdwijnen. Taken die al zijn ingedeeld blijven staan, met een markering.</p>
    <div class="rij"><button class="hoofd" data-weg="${esc(sleutel)}">Verwijderen</button><button data-annuleer>Annuleren</button></div>`;
  v.showModal();
}

async function allesDefinitief() {
  const dagen = openDagen();
  const punten = await actie("/api/definitief", {dagen, bevestigd: false});
  if (!punten?.length) return;
  const v = $("#bevestig");
  v.dataset.dagen = dagen.join(",");
  v.innerHTML = `<h2>Toch definitief maken?</h2><p>${punten.length} aandachtspunt(en):</p>
    <ul>${punten.map(p => `<li>${esc(p)}</li>`).join("")}</ul>
    <div class="rij"><button class="hoofd" data-bevestig>Definitief maken</button><button data-annuleer>Annuleren</button></div>`;
  v.showModal();
}

document.addEventListener("click", e => {
  const b = e.target.closest("button, tr.kan");
  if (!b || b.disabled) return;
  const d = b.dataset;
  const volgorde = (i, j) => {
    const l = S.prioriteiten.map(p => ({id: p.id, aan: p.aan}));
    [l[i], l[j]] = [l[j], l[i]];
    return actie("/api/prioriteiten", {prioriteiten: l});
  };
  if (d.tab) { tab = d.tab; wisselBron = null; teken(); }
  else if (b.id === "maak") actie("/api/voorstel", {}, "Bezig met indelen, dit kan ongeveer anderhalve minuut duren…").then(() => { tab = "indeling"; teken(); });
  else if (b.id === "ongedaan") actie("/api/ongedaan", {});
  else if (b.id === "stopwissel") { wisselBron = null; teken(); }
  else if (d.wedwijzig) { bewerkWed = d.wedwijzig; teken(); }
  else if (d.wedstop !== undefined) { bewerkWed = null; teken(); }
  else if (d.wedherstel) actie("/api/wedstrijd/herstel", {id: d.wedherstel});
  else if (d.zwherstel !== undefined) actie("/api/zwaarte/herstel", {});
  else if (d.weergave) { weergave = d.weergave; teken(); }
  else if (d.openlid) { openLid = openLid === d.openlid ? null : d.openlid; teken(); }
  else if (d.verwijder) vraagVerwijderen(d.verwijder);
  else if (d.weg) { $("#bevestig").close(); openLid = null; actie("/api/lid/verwijder", {lid: d.weg}); }
  else if (d.terug) actie("/api/lidregel", {lid: d.lid, veld: d.terug, waarde: null});
  else if (d.omhoog !== undefined) volgorde(+d.omhoog, +d.omhoog - 1);
  else if (d.omlaag !== undefined) volgorde(+d.omlaag, +d.omlaag + 1);
  else if (d.keuze) actie("/api/voorstel/kies", {keuze: d.keuze});
  else if (d.vast) actie("/api/vast", {plek: d.vast, vast: !S.plekken.find(p => p.id === d.vast).vast});
  else if (d.wissel) { wisselBron = d.wissel; teken(); }
  else if (d.plek) {
    if (wisselBron && wisselBron !== d.plek) { const a = wisselBron; wisselBron = null; actie("/api/wissel", {a, b: d.plek}); }
    else openKiezer(d.plek);
  }
  else if (d.sluit !== undefined) $("#kiezer").close();
  else if (d.kies !== undefined) { $("#kiezer").close(); actie("/api/plek", {plek: $("#kiezer").dataset.plek, lid: d.kies || null}); }
  else if (b.id === "alles") allesDefinitief();
  else if (d.annuleer !== undefined) $("#bevestig").close();
  else if (d.bevestig !== undefined) {
    $("#bevestig").close();
    actie("/api/definitief", {dagen: $("#bevestig").dataset.dagen.split(","), bevestigd: true});
  }
  else if (d.heropen) actie("/api/heropen", {dag: d.heropen});
  else if (d.png) maakPng(d.png);
});

document.addEventListener("change", e => {
  const el = e.target, d = el.dataset;
  if (el.id === "kort") { kort = el.checked; teken(); }
  else if (d.pubdag) { el.checked ? uitgesloten.delete(d.pubdag) : uitgesloten.add(d.pubdag); teken(); }
  else if (d.aan) actie("/api/prioriteiten", {prioriteiten: S.prioriteiten.map(p => ({id: p.id, aan: p.id === d.aan ? el.checked : p.aan}))});
  else if (d.zw) actie("/api/zwaarte", {soort: d.zw, veld: d.zwveld, waarde: Number(el.value)}).catch(() => teken());
  else if (d.veld) {
    let waarde = el.type === "checkbox" ? el.checked : el.value;
    if (d.veld === "fluiten" || d.veld === "bezet") {
      const eigenaar = d.team ? `[data-team="${d.team}"]` : "[data-lid]";
      waarde = [...document.querySelectorAll(`input${eigenaar}[data-veld="${d.veld}"]:checked`)].map(i => i.value);
    }
    if (d.team) actie("/api/teamregel", {team: d.team, veld: d.veld, waarde});
    else actie("/api/lidregel", {lid: d.lid, veld: d.veld, waarde});
  }
});

document.addEventListener("submit", e => {
  e.preventDefault();
  const f = new FormData(e.target);
  if (e.target.id === "periode") actie("/api/wedstrijden", {start: f.get("start"), eind: f.get("eind")}, "Wedstrijden ophalen…");
  else if (e.target.id === "wedform") actie("/api/wedstrijd", {id: bewerkWed, datum: f.get("datum"), tijd: f.get("tijd")})
    .then(() => { bewerkWed = null; teken(); }, () => {});
  else if (e.target.id === "leden") actie("/api/leden", f, "Ledenlijst inlezen…");
  else if (e.target.id === "nieuwlid") actie("/api/lid", {naam: f.get("naam"), team: f.get("team"), bank: f.get("bank"),
    taken: f.has("taken"), eerdere: f.get("eerdere")}).then(() => melding(`${f.get("naam").trim()} is toegevoegd.`), () => {});
});

document.addEventListener("toggle", e => { if (e.target.id === "wedstrijdlijst") toonWedstrijden = e.target.open; }, true);

api("/api/staat").then(s => { S = s; teken(); });
