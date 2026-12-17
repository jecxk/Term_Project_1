/* Party or country? — interactive dashboard. Data: data.js (built by build_data.py). */
(() => {
"use strict";
const E = window.EP;
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt = (n) => n.toLocaleString("en-US");
const pct = (n, d = 0) => `${(+n).toFixed(d)}%`;

/* ---------------------------------------------------------------- groups & countries */
const G = {
  GUE_NGL: { s: "The Left", n: "The Left", c: "#8B1A1A", side: "Far left" },
  GREEN_EFA: { s: "Greens/EFA", n: "Greens/European Free Alliance", c: "#3A9E3A", side: "Left" },
  SD: { s: "S&D", n: "Socialists & Democrats", c: "#E3242B", side: "Centre-left" },
  RENEW: { s: "Renew", n: "Renew Europe", c: "#F5B700", side: "Centre" },
  EPP: { s: "EPP", n: "European People's Party", c: "#1F5FA8", side: "Centre-right" },
  ECR: { s: "ECR", n: "European Conservatives and Reformists", c: "#4FA3D9", side: "Right" },
  PFE: { s: "PfE", n: "Patriots for Europe", c: "#4B2C83", side: "Far right" },
  ESN: { s: "ESN", n: "Europe of Sovereign Nations", c: "#7A4E2A", side: "Far right" },
  NI: { s: "Non-attached", n: "Non-attached MEPs", c: "#A0A0A0", side: "No group" },
};
const ORDER = E.order, ALLG = [...ORDER, "NI"];
const C = {
  AUT: ["Austria", "AT"], BEL: ["Belgium", "BE"], BGR: ["Bulgaria", "BG"], HRV: ["Croatia", "HR"], CYP: ["Cyprus", "CY"],
  CZE: ["Czechia", "CZ"], DNK: ["Denmark", "DK"], EST: ["Estonia", "EE"], FIN: ["Finland", "FI"], FRA: ["France", "FR"],
  DEU: ["Germany", "DE"], GRC: ["Greece", "GR"], HUN: ["Hungary", "HU"], IRL: ["Ireland", "IE"], ITA: ["Italy", "IT"],
  LVA: ["Latvia", "LV"], LTU: ["Lithuania", "LT"], LUX: ["Luxembourg", "LU"], MLT: ["Malta", "MT"], NLD: ["Netherlands", "NL"],
  POL: ["Poland", "PL"], PRT: ["Portugal", "PT"], ROU: ["Romania", "RO"], SVK: ["Slovakia", "SK"], SVN: ["Slovenia", "SI"],
  ESP: ["Spain", "ES"], SWE: ["Sweden", "SE"],
};
const flag = (c) => (C[c] ? [...C[c][1]].map((ch) => String.fromCodePoint(127397 + ch.charCodeAt(0))).join("") : "");
const cname = (c) => (C[c] ? C[c][0] : c);
const POS = { FOR: "var(--for)", AGAINST: "var(--against)", ABSTENTION: "var(--abst)" };
const narrow = () => window.innerWidth < 640;

/* ---------------------------------------------------------------- tooltip */
const tip = $("#tip");
let tipLocked = null;
function showTip(html, x, y) {
  tip.innerHTML = html;
  tip.style.opacity = 1;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  let left = x + 14, top = y + 14;
  if (left + w > window.innerWidth - 8) left = Math.max(8, x - w - 14);
  if (top + h > window.innerHeight - 8) top = Math.max(8, y - h - 14);
  tip.style.left = left + "px"; tip.style.top = top + "px";
}
const hideTip = () => { tip.style.opacity = 0; };
document.addEventListener("pointermove", (e) => {
  if (e.pointerType === "touch") return;
  const t = e.target.closest("[data-tip]");
  t ? showTip(t.dataset.tip, e.clientX, e.clientY) : hideTip();
});
document.addEventListener("pointerdown", (e) => {
  const t = e.target.closest("[data-tip]");
  if (e.pointerType === "touch" && t) { showTip(t.dataset.tip, e.clientX, e.clientY); tipLocked = t; }
  else if (e.pointerType === "touch") hideTip();
});
window.addEventListener("scroll", () => { if (tipLocked) { hideTip(); tipLocked = null; } }, { passive: true });

/* ---------------------------------------------------------------- small helpers */
function seg(id, cb) {
  const el = $(id);
  el.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    el.querySelectorAll("button").forEach((x) => x.classList.toggle("on", x === b));
    cb(b.dataset.v);
  });
}
const svgOpen = (w, h, extra = "") => `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" ${extra} xmlns="http://www.w3.org/2000/svg">`;
function hbar({ label, value, max = 100, color, text, tipHtml, bold, muted }) {
  return `<div class="hb${bold ? " bold" : ""}${muted ? " muted" : ""}" ${tipHtml ? `data-tip="${esc(tipHtml)}"` : ""}>
    <div class="lab">${label}</div>
    <div class="trk"><div class="fill" style="width:${(value / max) * 100}%;background:${color}"></div></div>
    <div class="val">${text ?? pct(value)}</div></div>`;
}
function mix(a, b, t) {
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const A = p(a), B = p(b);
  return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, "0")).join("");
}
const lum = (h) => { const [r, g, b] = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };

/* ================================================================ HERO: hemicycle */
let hemiFocus = null;
function drawHemi() {
  const el = $("#hemi"), w = el.clientWidth || 480, h = Math.round(w * 0.54);
  const rows = 12, r0 = 0.36, total = 720;
  const radii = [...Array(rows)].map((_, i) => r0 + ((1 - r0) * i) / (rows - 1));
  const sumR = radii.reduce((a, b) => a + b, 0);
  let counts = radii.map((r) => Math.round((total * r) / sumR));
  counts[rows - 1] += total - counts.reduce((a, b) => a + b, 0);
  const seats = [];
  radii.forEach((r, i) => { for (let k = 0; k < counts[i]; k++) seats.push({ r, a: Math.PI * (1 - k / (counts[i] - 1)) }); });
  seats.sort((p, q) => q.a - p.a || p.r - q.r);
  const owner = []; ALLG.forEach((g) => { for (let i = 0; i < (E.seats[g] || 0); i++) owner.push(g); });
  const R = w / 2 - 6, cx = w / 2, cy = h - 4, gap = (R * (1 - r0)) / (rows - 1), dr = Math.min(gap * 0.42, 5.2);
  let s = svgOpen(w, h);
  seats.forEach((p, i) => {
    const g = owner[i] || "NI";
    const op = hemiFocus && hemiFocus !== g ? 0.18 : 1;
    s += `<circle cx="${(cx + R * p.r * Math.cos(p.a)).toFixed(1)}" cy="${(cy - R * p.r * Math.sin(p.a)).toFixed(1)}" r="${dr}" fill="${G[g].c}" opacity="${op}" data-g="${g}" data-tip="${esc(`<b>${G[g].s}</b> · ${G[g].side}<br>${E.seats[g]} seats`)}"/>`;
  });
  const f = hemiFocus ? E.seats[hemiFocus] : 720;
  s += `<text x="${cx}" y="${cy - R * r0 * 0.42}" text-anchor="middle" fill="#fff" font-family="Montserrat" font-weight="800" font-size="${Math.max(20, w * 0.07)}">${f}</text>`;
  s += `<text x="${cx}" y="${cy - 6}" text-anchor="middle" fill="#c3cdea" font-size="${Math.max(10.5, w * 0.024)}">${hemiFocus ? G[hemiFocus].s + " seats" : narrow() ? "seats" : "seats · 361 for a majority"}</text>`;
  el.innerHTML = s + "</svg>";
}
function hemiLegend() {
  $("#hemi-legend").innerHTML = ALLG.map((g) => `<span data-g="${g}"><i class="dot" style="background:${G[g].c}"></i>${esc(G[g].s)} ${E.seats[g]}</span>`).join("");
  const set = (g) => { if (g !== hemiFocus) { hemiFocus = g; drawHemi(); } };
  ["#hemi", "#hemi-legend"].forEach((id) => {
    $(id).addEventListener("pointerover", (e) => { const t = e.target.closest("[data-g]"); set(t ? t.dataset.g : null); });
    $(id).addEventListener("pointerleave", () => set(null));
  });
}

/* ================================================================ DATA */
function drawFunnel() {
  const L = ["All roll-call votes<br>Jul 2019 – Nov 2026", "Final votes only<br><code>is_main</code> = True", "Current Parliament<br>since 16 July 2024", "Climate &amp; energy<br>OEIL 3.70 · 3.60"];
  $("#funnel").innerHTML = E.funnel.map((n, i) => `<div class="step"><div class="v">${fmt(n)}</div><div class="l">${L[i]}</div><div class="bar"><i style="width:${Math.max(1.5, (n / E.funnel[0]) * 100)}%"></i></div></div>`).join("");
}
let topicMode = "10";
function drawTopics() {
  const list = topicMode === "10" ? E.topics.slice(0, 10) : E.topics;
  const max = E.topics[0].votes;
  $("#topics").innerHTML = `<div class="hbars" style="--lw:${narrow() ? 150 : 210}px">` + list.map((t) => hbar({
    label: narrow() ? esc(t.label.length > 30 ? t.label.slice(0, 28) + "…" : t.label) : `<span class="code-t">${t.code}</span> ${esc(t.label.length > 46 ? t.label.slice(0, 44) + "…" : t.label)}`,
    value: t.votes, max, color: t.code.startsWith("3.70") ? "#2a78d6" : "#f2a900", text: t.votes,
    tipHtml: `<b>${t.code}</b> ${esc(t.label)}<br>${t.votes} final votes`,
  })).join("") + "</div>";
}
function drawSchema() {
  const T = [
    ["votes", "25,962", ["<b>id</b>", "timestamp", "display_title", "is_main", "count_for / against"], 1],
    ["member_votes", "18.4 M", ["<i>vote_id</i>", "<i>member_id</i>", "position", "<i>group_code</i>", "country_code"], 1],
    ["members", "1,280", ["<b>id</b>", "first_name", "last_name", "country_code"]],
    ["groups", "11", ["<b>code</b>", "label", "short_label"]],
    ["oeil_subject_votes", "49,045", ["<i>vote_id</i>", "<i>oeil_subject_code</i>"]],
    ["oeil_subjects", "379", ["<b>code</b>", "label"]],
  ];
  $("#schema").innerHTML = T.map(([n, rows, cols, core]) => `<div class="tbl${core ? " core" : ""}"><h4>${n}<span>${rows}</span></h4><ul>${cols.map((c) => `<li>${c}</li>`).join("")}</ul></div>`).join("");
}
function drawTypes() {
  const cols = { "Vote on a text": "#1f4fbf", "Rejection of a proposal": "#e0582b", "Objection to a measure": "#f2a900", "Urgent procedure": "#8a93a8", "Opening negotiations": "#c3c8d4" };
  const tot = Object.values(E.voteTypes).reduce((a, b) => a + b, 0);
  const bar = Object.entries(E.voteTypes).map(([k, v]) => `<div style="width:${(v / tot) * 100}%;background:${cols[k]}" data-tip="${esc(`<b>${k}</b><br>${v} of ${tot} votes`)}"></div>`).join("");
  const leg = Object.entries(E.voteTypes).map(([k, v]) => `<span><i class="sq" style="background:${cols[k]}"></i>${k} <b>${v}</b></span>`).join("");
  $("#types").innerHTML = `<div class="stack">${bar}</div><div class="legend" style="margin-top:10px">${leg}</div>
    <div class="note">In a rejection or an objection, voting FOR means <i>opposing</i> the proposal — so we study who votes together, not who is "pro-climate".</div>`;
}

/* ================================================================ Q1 */
let agreeMode = "all";
function drawAgree() {
  const a = E.agree[agreeMode];
  const rows = [["Group colleagues <br>from other countries", a.g, "#1f4fbf"], ["Compatriots <br>from other groups", a.c, "#8fb3e3"], ["MEPs who share <br>neither (baseline)", a.b, "#8fb3e3"]];
  $("#agree").innerHTML = rows.map(([l, v, col], i) => `<div class="ag-row">
     <div class="ag-l">${l}</div>
     <div class="ag-t" data-tip="${esc(`<b>${pct(v, 1)}</b> took the same position<br><span class='m'>average over ${E.agree.n} MEPs</span>`)}">
       <div class="ag-f" style="width:${v}%;background:${col}"><span>${pct(v)}</span></div><div class="ag-r">${100 - v > 25 ? pct(100 - v) + " different" : ""}</div></div></div>`).join("")
    + `<div class="note">Each bar = 100% of the votes. ${agreeMode === "all" ? "All 114 climate votes." : "One vote per law (76 votes): the same picture."} Gap group − country: <b>${(a.g - a.c).toFixed(1)} points</b>.</div>`;
}
let country = "";
function countryOptions() {
  const cs = [...new Set(E.meps.map((m) => m.c))].filter((c) => C[c]).sort((a, b) => cname(a).localeCompare(cname(b)));
  const opts = cs.map((c) => `<option value="${c}">${flag(c)} ${cname(c)} (${E.meps.filter((m) => m.c === c && m.x != null).length})</option>`).join("");
  $("#country-a").innerHTML = `<option value="">🇪🇺 All countries — highlight one…</option>` + opts;
  $("#country-b").innerHTML = opts;
  const on = (v) => { country = v; $("#country-a").value = v; if (v) $("#country-b").value = v; drawScatter(); drawPCA(); };
  $("#country-a").addEventListener("change", (e) => on(e.target.value));
  $("#country-b").addEventListener("change", (e) => on(e.target.value));
  return on;
}
function axes(s, X, Y, xt, yt, w, h, m) {
  xt.forEach((t) => { s.push(`<line x1="${X(t)}" x2="${X(t)}" y1="${m.t}" y2="${h - m.b}" stroke="#eef0f5"/><text x="${X(t)}" y="${h - m.b + 16}" font-size="11" fill="#6b7489" text-anchor="middle">${t}%</text>`); });
  yt.forEach((t) => { s.push(`<line x1="${m.l}" x2="${w - m.r}" y1="${Y(t)}" y2="${Y(t)}" stroke="#eef0f5"/><text x="${m.l - 6}" y="${Y(t) + 4}" font-size="11" fill="#6b7489" text-anchor="end">${t}%</text>`); });
}
function mepTip(m) {
  return `<b>${esc(m.n)}</b><br>${flag(m.c)} ${cname(m.c)} · ${esc(G[m.g].s)}` + (m.ag != null ? `<br><span class='m'>agrees with group ${pct(m.ag)} · with country ${pct(m.ac)}</span>` : "");
}
function drawScatter() {
  const el = $("#mepscatter"), w = el.clientWidth || 400, h = Math.round(Math.min(w * 0.95, 420));
  const m = { l: 40, r: 12, t: 10, b: 38 };
  const pts = E.meps.filter((p) => p.ag != null);
  const lo = 30, ylo = 50, X = (v) => m.l + ((v - lo) / (100 - lo)) * (w - m.l - m.r), Y = (v) => h - m.b - ((v - ylo) / (100 - ylo)) * (h - m.t - m.b);
  const s = [svgOpen(w, h)];
  axes(s, X, Y, [30, 50, 70, 90], [50, 60, 70, 80, 90, 100], w, h, m);
  s.push(`<path d="M${X(lo)},${Y(ylo)} L${X(ylo)},${Y(ylo)} L${X(100)},${Y(100)} L${X(lo)},${Y(100)} Z" fill="#1f4fbf" opacity=".05"/>`);
  s.push(`<line x1="${X(ylo)}" y1="${Y(ylo)}" x2="${X(100)}" y2="${Y(100)}" stroke="#8a93a8" stroke-dasharray="4 4"/>`);
  s.push(`<text x="${X(32)}" y="${Y(53)}" font-size="11.5" font-weight="600" fill="#1f4fbf">↖ closer to the group</text>`);
  s.push(`<text x="${X(99)}" y="${Y(56)}" font-size="11.5" font-weight="600" fill="#8a93a8" text-anchor="end">closer to the country ↘</text>`);
  const sorted = country ? [...pts].sort((a, b) => (a.c === country) - (b.c === country)) : pts;
  sorted.forEach((p) => {
    const hi = !country || p.c === country;
    s.push(`<circle cx="${X(p.ac).toFixed(1)}" cy="${Y(p.ag).toFixed(1)}" r="${country && hi ? 4.6 : 3.1}" fill="${hi ? G[p.g].c : "#d5dae4"}" fill-opacity="${hi ? 0.82 : 0.6}" stroke="${country && hi ? "#fff" : "none"}" stroke-width="1.2" data-tip="${esc(mepTip(p))}"/>`);
  });
  const ex = pts.find((p) => p.ag <= p.ac);
  if (ex) s.push(`<circle cx="${X(ex.ac)}" cy="${Y(ex.ag)}" r="8" fill="none" stroke="#f2b705" stroke-width="2.5"/><text x="${X(ex.ac) + 11}" y="${Y(ex.ag) + 4}" font-size="11.5" font-weight="700" fill="#14213d" paint-order="stroke" stroke="#fff" stroke-width="3">the 1 exception</text>`);
  s.push(`<text x="${(m.l + w - m.r) / 2}" y="${h - 4}" font-size="11.5" fill="#3d4760" text-anchor="middle">agrees with compatriots from other groups →</text>`);
  s.push(`<text transform="translate(11 ${(m.t + h - m.b) / 2}) rotate(-90)" font-size="11.5" fill="#3d4760" text-anchor="middle">agrees with group colleagues →</text>`);
  el.innerHTML = s.join("") + "</svg>";
}

let mapMode = "group", hiddenG = new Set(), found = null;
function drawChips() {
  $("#map-chips").innerHTML = ALLG.map((g) => `<button class="chip${hiddenG.has(g) ? " off" : ""}" data-g="${g}"><i class="dot" style="background:${G[g].c}"></i>${esc(G[g].s)}</button>`).join("");
}
function drawPCA() {
  const el = $("#pca"), w = el.clientWidth || 800, h = Math.round(narrow() ? w * 1.0 : Math.min(w * 0.56, 560));
  const pts = E.meps.filter((p) => p.x != null);
  const m = { l: 10, r: 10, t: 10, b: 30 };
  const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (w - m.l - m.r), Y = (v) => m.t + (1 - (v - y0) / (y1 - y0)) * (h - m.t - m.b);
  const r = narrow() ? 2.7 : 3.6;
  const s = [svgOpen(w, h)];
  s.push(`<rect x="0" y="0" width="${w}" height="${h - m.b + 6}" rx="14" fill="#f7f9fd"/>`);
  const cmode = mapMode === "country" && country;
  const order = cmode ? [...pts].sort((a, b) => (a.c === country) - (b.c === country)) : pts;
  order.forEach((p) => {
    let fill = G[p.g].c, op = 0.85, rr = r, stroke = "none";
    if (hiddenG.has(p.g)) { op = 0.07; }
    if (cmode) { if (p.c === country) { rr = r + 2.2; stroke = "#fff"; } else { fill = "#cfd5e1"; op = 0.55; rr = r * 0.8; } }
    s.push(`<circle cx="${X(p.x).toFixed(1)}" cy="${Y(p.y).toFixed(1)}" r="${rr}" fill="${fill}" fill-opacity="${op}" stroke="${stroke}" stroke-width="1.3" data-tip="${esc(mepTip(p))}"/>`);
  });
  if (!cmode) {
    ALLG.filter((g) => g !== "NI" && !hiddenG.has(g)).forEach((g) => {
      const q = pts.filter((p) => p.g === g); if (!q.length) return;
      const mx = q.reduce((a, p) => a + p.x, 0) / q.length, my = q.reduce((a, p) => a + p.y, 0) / q.length;
      s.push(`<text x="${X(mx)}" y="${Y(my) - 14}" text-anchor="middle" font-family="Montserrat" font-weight="800" font-size="${narrow() ? 11 : 13}" fill="#14213d" paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round" pointer-events="none">${esc(G[g].s)}</text>`);
    });
  }
  if (found) {
    const p = pts.find((q) => q.id === found.id);
    if (p) s.push(`<circle cx="${X(p.x)}" cy="${Y(p.y)}" r="11" fill="none" stroke="#f2b705" stroke-width="3"/><text x="${X(p.x)}" y="${Y(p.y) - 16}" text-anchor="middle" font-weight="700" font-size="12.5" fill="#14213d" paint-order="stroke" stroke="#fff" stroke-width="4">${esc(p.n)} ${flag(p.c)}</text>`);
  }
  s.push(`<text x="${m.l + 4}" y="${h - 8}" font-size="12" fill="#3d4760">← votes like the left</text><text x="${w - m.r - 4}" y="${h - 8}" font-size="12" fill="#3d4760" text-anchor="end">votes like the right →</text>`);
  el.innerHTML = s.join("") + "</svg>";
  if (cmode) {
    const q = pts.filter((p) => p.c === country), by = {};
    q.forEach((p) => (by[p.g] = (by[p.g] || 0) + 1));
    $("#map-note").innerHTML = `<b>${flag(country)} ${cname(country)}</b>: ${q.length} MEPs spread over <b>${Object.keys(by).length} groups</b> — ` +
      ALLG.filter((g) => by[g]).map((g) => `${esc(G[g].s)} ${by[g]}`).join(" · ") + `. Same passport, opposite ends of the map.`;
  } else {
    $("#map-note").innerHTML = `If MEPs voted by country, the colours would be mixed. They form clean clusters, from The Left to ESN, with the EPP in the middle (axes keep ${E.pcaVar[0]}% and ${E.pcaVar[1]}% of the differences). Switch to <b>Pick a country</b>: its MEPs are spread across the whole map.`;
  }
}

/* ================================================================ Q2 */
let unityMode = 0;
function drawUnity() {
  const rows = ALLG.map((g) => ({ g, v: E.unity[g][unityMode] })).sort((a, b) => (a.g === "NI") - (b.g === "NI") || b.v - a.v);
  $("#unity").innerHTML = `<div class="hbars" style="--lw:${narrow() ? 96 : 150}px">` + rows.map(({ g, v }) => {
    let worst = null;
    E.votes.forEach((x) => { if (x.u[g] != null && (!worst || x.u[g] < worst.u[g])) worst = x; });
    const t = `<b>${esc(G[g].n)}</b><br>Unity ${pct(v, 1)}` + (worst && g !== "NI" ? `<br><span class='m'>Most divided vote: ${esc(worst.t.slice(0, 70))} (${worst.d}) — ${pct(worst.u[g])}</span>` : "");
    return hbar({ label: `<i class="dot" style="background:${G[g].c}"></i> ${esc(G[g].s)}`, value: v, color: g === "NI" ? "#c3c8d4" : G[g].c, text: pct(v), tipHtml: t, muted: g === "NI" });
  }).join("") + "</div>";
}
function stack(c, big) {
  const [f, a, ab] = c, t = f + a + ab || 1;
  const segs = [[f, "FOR"], [a, "AGAINST"], [ab, "ABSTENTION"]].filter(([n]) => n > 0)
    .map(([n, k]) => `<div style="width:${(n / t) * 100}%;background:${POS[k]}" data-tip="${esc(`<b>${k}</b> ${n} (${pct((n / t) * 100)})`)}">${(n / t) > (big ? 0.07 : 0.12) ? n : ""}</div>`).join("");
  return `<div class="stack${big ? " big" : ""}">${segs}</div>`;
}
function drawUnityEx() {
  const v1 = E.votes.find((v) => v.id === 170398), v2 = E.votes.find((v) => /Soil Monitoring/.test(v.t));
  const leg = `<div class="legend" style="margin-top:6px"><span><i class="sq" style="background:var(--for)"></i>FOR</span><span><i class="sq" style="background:var(--against)"></i>AGAINST</span><span><i class="sq" style="background:var(--abst)"></i>ABSTENTION</span></div>`;
  if (v1) $("#unity-ex").innerHTML = stack(v1.g.EPP, true) + leg;
  if (v2) $("#unity-ex2").innerHTML = stack(v2.g.EPP, true) + `<div class="note" style="margin-top:6px">73 FOR · 72 AGAINST · 3 abstentions → unity ${pct(v2.u.EPP)}</div>`;
}

/* ================================================================ Q3 */
let heatMode = "climate", pair = [4, 7];
function drawHeat() {
  const el = $("#heat"), w = Math.min(el.clientWidth || 520, 560), n = ORDER.length;
  const lw = narrow() ? 64 : 84, top = narrow() ? 58 : 64, cell = Math.floor((w - lw - 4) / n), h = top + cell * n + 4;
  const s = [svgOpen(w, h)];
  const M = E.heat.climate, O = E.heat.other;
  ORDER.forEach((g, j) => s.push(`<text transform="translate(${lw + cell * j + cell / 2 + 4} ${top - 8}) rotate(-40)" font-size="${narrow() ? 10.5 : 12}" fill="#3d4760" font-weight="600">${esc(G[g].s)}</text>`));
  ORDER.forEach((a, i) => {
    s.push(`<text x="${lw - 8}" y="${top + cell * i + cell / 2 + 4}" font-size="${narrow() ? 10.5 : 12}" fill="#3d4760" font-weight="600" text-anchor="end">${esc(G[a].s)}</text>`);
    ORDER.forEach((b, j) => {
      const x = lw + cell * j, y = top + cell * i;
      if (i === j) { s.push(`<rect x="${x + 1}" y="${y + 1}" width="${cell - 2}" height="${cell - 2}" rx="5" fill="#f4f6fb"/>`); return; }
      let v, fill;
      if (heatMode === "diff") {
        v = M[i][j] - O[i][j]; const t = Math.min(1, Math.abs(v) / 40);
        fill = v >= 0 ? mix("#f1f2f5", "#1d4fb8", t) : mix("#f1f2f5", "#d4511f", t);
      } else { v = (heatMode === "climate" ? M : O)[i][j]; fill = mix("#eef3fb", "#0b2e7a", Math.max(0, (v - 15) / 85)); }
      const sel = (pair[0] === i && pair[1] === j) || (pair[0] === j && pair[1] === i);
      const txt = heatMode === "diff" ? (v > 0 ? "+" : "") + Math.round(v) : Math.round(v);
      const tt = `<b>${esc(G[a].s)} &amp; ${esc(G[b].s)}</b><br>Climate: ${pct(M[i][j])} · Other topics: ${pct(O[i][j])}<br><span class='m'>difference ${(M[i][j] - O[i][j] > 0 ? "+" : "") + Math.round(M[i][j] - O[i][j])} points</span>`;
      s.push(`<g class="hc" data-i="${i}" data-j="${j}" data-tip="${esc(tt)}" style="cursor:pointer"><rect x="${x + 1}" y="${y + 1}" width="${cell - 2}" height="${cell - 2}" rx="5" fill="${fill}" ${sel ? 'stroke="#f2b705" stroke-width="3"' : ""}/>` +
        `<text x="${x + cell / 2}" y="${y + cell / 2 + 4.5}" text-anchor="middle" font-size="${cell < 40 ? 11 : 13.5}" font-weight="${sel ? 800 : 600}" fill="${lum(fill) < 0.5 ? "#fff" : "#14213d"}" pointer-events="none">${txt}</text></g>`);
    });
  });
  el.innerHTML = s.join("") + "</svg>";
  const notes = {
    climate: "Darker = more often together. Two blocs appear: The Left · Greens/EFA · S&amp;D · Renew on one side, ECR · PfE · ESN on the other. The EPP row sits in between.",
    other: "On the 652 other final votes, the EPP is much closer to the centre-left and far from ESN (22%).",
    diff: "Blue = together <b>more</b> often on climate than on other topics; orange = <b>less</b>. The EPP moves right: +29 points with ESN, −17 with the Greens.",
  };
  $("#heat-note").innerHTML = notes[heatMode];
}
function drawPair() {
  const [i, j] = pair, a = ORDER[i], b = ORDER[j];
  $("#pair-title").textContent = `${G[a].s} & ${G[b].s}`;
  const c = E.heat.climate[i][j], o = E.heat.other[i][j], d = c - o;
  $("#pair").innerHTML = `<div class="hbars" style="--lw:96px">` +
    hbar({ label: "Climate", value: c, color: "#1f4fbf", text: pct(c) }) + hbar({ label: "Other topics", value: o, color: "#9aa3b8", text: pct(o) }) + "</div>" +
    `<div class="note">${Math.abs(d) < 3 ? "About the same on climate as on other topics." : `On climate they agree <b>${Math.abs(Math.round(d))} points ${d > 0 ? "more" : "less"}</b> often than on other topics.`}</div>`;
}
function drawMajority() {
  const L = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW"], Rr = ["ECR", "PFE", "ESN"];
  const rows = [["Left &amp; centre + EPP", [...L, "EPP"]], ["Right + EPP", ["EPP", ...Rr]], ["Left &amp; centre alone", L], ["Right alone", Rr]];
  $("#majority").innerHTML = rows.map(([lab, gs], ri) => {
    const tot = gs.reduce((a, g) => a + E.seats[g], 0), ok = tot >= 361;
    return `<div class="mj"><div class="mj-l">${lab}</div><div class="mj-t">${gs.map((g) => `<div style="width:${(E.seats[g] / 720) * 100}%;background:${G[g].c}" data-tip="${esc(`<b>${G[g].s}</b> ${E.seats[g]} seats`)}"></div>`).join("")}<i style="left:${(361 / 720) * 100}%"></i>${ri === 0 ? `<em style="left:${(361 / 720) * 100}%">majority 361</em>` : ""}</div>
      <div class="mj-v ${ok ? "ok" : "ko"}">${tot} ${ok ? "✓" : "✗"}</div></div>`;
  }).join("");
}

/* ================================================================ Q4 */
function drawDivision() {
  const short = { "Environment and energy": "Climate & energy", "Foreign and security policy": "Foreign & security", "Relations with other countries": "External relations", "Information and communication": "Info. & communication" };
  $("#division").innerHTML = `<div class="hbars" style="--lw:${narrow() ? 118 : 150}px">` + E.division.map((d) => {
    const cl = d.name === "Environment and energy", ot = d.name === "All other topics";
    return hbar({ label: esc(short[d.name] || d.name), value: d.won, color: cl ? "#1f4fbf" : ot ? "#5c6479" : "#c3c8d4", text: pct(d.won), bold: cl || ot, tipHtml: `<b>${esc(d.name)}</b><br>${d.votes} final votes · ${pct(d.won, 1)} on the winning side` });
  }).join("") + `</div><div class="note">Bars start at 0. The differences are small: 77% to 88%.</div>`;
}
function drawStrip() {
  const el = $("#strip"), w = el.clientWidth || 480, r = narrow() ? 4.2 : 5.2, m = { l: 14, r: 14 };
  const X = (v) => m.l + ((v - 50) / 50) * (w - m.l - m.r);
  const placed = [], vs = [...E.votes].sort((a, b) => a.win - b.win);
  let maxUp = 0;
  vs.forEach((v) => {
    const x = X(v.win); let k = 0;
    while (placed.some((p) => Math.abs(p.x - x) < 2 * r + 1 && p.k === k)) k++;
    placed.push({ x, k, v }); maxUp = Math.max(maxUp, k);
  });
  const step = 2 * r + 1, base = 30 + maxUp * step, h = base + 44;
  const s = [svgOpen(w, h)];
  [50, 60, 70, 80, 90, 100].forEach((t) => s.push(`<line x1="${X(t)}" x2="${X(t)}" y1="14" y2="${base + 10}" stroke="#eef0f5"/><text x="${X(t)}" y="${base + 26}" font-size="11" fill="#6b7489" text-anchor="middle">${t}%</text>`));
  const avgC = E.division.find((d) => d.name === "Environment and energy").won, avgO = E.division.find((d) => d.name === "All other topics").won;
  s.push(`<line x1="${X(avgC)}" x2="${X(avgC)}" y1="6" y2="${base + 10}" stroke="#1f4fbf" stroke-width="2" stroke-dasharray="4 3"/><text x="${X(avgC) - 4}" y="10" font-size="11" font-weight="700" fill="#1f4fbf" text-anchor="end">climate ${pct(avgC)}</text>`);
  s.push(`<line x1="${X(avgO)}" x2="${X(avgO)}" y1="6" y2="${base + 10}" stroke="#5c6479" stroke-width="1.5" stroke-dasharray="2 3"/><text x="${X(avgO) + 4}" y="10" font-size="11" fill="#5c6479">other ${pct(avgO)}</text>`);
  placed.forEach(({ x, k, v }) => {
    const ad = v.r === "ADOPTED";
    s.push(`<circle class="sv" data-id="${v.id}" cx="${x.toFixed(1)}" cy="${base - k * step}" r="${r}" fill="${ad ? "#10296a" : "#fff"}" stroke="${ad ? "#fff" : "#e0582b"}" stroke-width="${ad ? 1 : 2}" style="cursor:pointer" data-tip="${esc(`<b>${esc(v.t.slice(0, 90))}</b><br>${v.d} · ${v.r} ${v.f}–${v.a}<br><span class='m'>winning side ${pct(v.win)} · tap to explore</span>`)}"/>`);
  });
  s.push(`<text x="${X(50)}" y="${h - 2}" font-size="11.5" fill="#3d4760">← split in half</text><text x="${X(100)}" y="${h - 2}" font-size="11.5" fill="#3d4760" text-anchor="end">unanimous →</text>`);
  el.innerHTML = s.join("") + "</svg>";
}

/* ================================================================ EXPLORER */
let vSel = 170398, vSort = "close", vQuery = "";
function drawVList() {
  const q = vQuery.trim().toLowerCase();
  let list = E.votes.filter((v) => !q || v.t.toLowerCase().includes(q) || (v.proc || "").toLowerCase().includes(q) || v.type.toLowerCase().includes(q));
  list = list.sort(vSort === "close" ? (a, b) => a.win - b.win : (a, b) => b.d.localeCompare(a.d));
  $("#vlist").innerHTML = list.map((v) => `<div class="vrow${v.id === vSel ? " on" : ""}" data-id="${v.id}"><span class="d">${v.d}</span><span class="t">${esc(v.t)}</span><span class="pill ${v.r}">${v.f}–${v.a}</span></div>`).join("") || `<div style="padding:16px;color:var(--muted)">No vote matches “${esc(vQuery)}”.</div>`;
  $("#vcount").textContent = `${list.length} of ${E.votes.length} votes · ${vSort === "close" ? "most divided first" : "newest first"}`;
}
function drawVDetail() {
  const v = E.votes.find((x) => x.id === vSel); if (!v) return;
  const pos = (c) => { const [f, a, ab] = c; const t = f + a + ab; if (!t) return "—"; return f >= a && f >= ab ? "FOR" : a >= ab ? "AGAINST" : "ABSTENTION"; };
  const camps = { FOR: [], AGAINST: [], ABSTENTION: [] };
  ORDER.forEach((g) => { const p = pos(v.g[g]); if (camps[p]) camps[p].push(G[g].s); });
  const d = new Date(v.d + "T12:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });
  $("#vdetail").innerHTML = `<div class="vhead"><span class="type">${esc(v.type)}</span><h3>${esc(v.t)}</h3>
      <div class="meta">${d}${v.proc ? " · " + esc(v.proc) : ""} · <span class="pill ${v.r}">${v.r}</span></div></div>
    <div class="tally"><div><b style="color:var(--for)">${v.f}</b><span>FOR</span></div><div><b style="color:var(--against)">${v.a}</b><span>AGAINST</span></div><div><b style="color:#7b8396">${v.ab}</b><span>ABSTENTION</span></div></div>
    <div class="note" style="margin:0 0 12px">Winning side: <b>${pct(v.win)}</b> of MEPs who voted FOR or AGAINST ${v.win < 65 ? "— a close, divided vote." : v.win > 90 ? "— almost unanimous." : "."}</div>
    <div class="legend" style="margin-bottom:8px"><span><i class="sq" style="background:var(--for)"></i>FOR</span><span><i class="sq" style="background:var(--against)"></i>AGAINST</span><span><i class="sq" style="background:var(--abst)"></i>ABSTENTION</span><span style="color:var(--muted)">· left → right</span></div>
    ${ALLG.map((g) => { const c = v.g[g], t = c[0] + c[1] + c[2]; return `<div class="gv"><div class="gv-l"><i class="dot" style="background:${G[g].c}"></i>${esc(G[g].s)}</div>${t ? stack(c) : '<div class="stack"></div>'}<div class="gv-u">${g !== "NI" && v.u[g] != null ? pct(v.u[g]) : ""}</div></div>`; }).join("")}
    <div class="note" style="margin-top:4px">Right column: group unity on this vote.</div>
    <div class="camps">${Object.entries(camps).filter(([, l]) => l.length).map(([k, l]) => `<div><span class="sq" style="background:${POS[k]}"></span><b>${k}</b> ${l.map(esc).join(", ")}</div>`).join("")}</div>
    <a class="ext" href="https://howtheyvote.eu/votes/${v.id}" target="_blank" rel="noopener">See this vote on HowTheyVote.eu ↗</a>`;
}
function selectVote(id, scroll) {
  vSel = id; drawVList(); drawVDetail();
  const row = document.querySelector(`.vrow[data-id="${id}"]`);
  if (row) row.scrollIntoView({ block: "nearest" });
  if (scroll) $("#explore").scrollIntoView({ behavior: "smooth" });
}

/* ================================================================ HOW WE WORKED */
const FLOW = [
  ["❓", "Question & scope", "Problem statement, 4 sub-questions, what is in and out of scope.", "Keyhan · all", "README.md"],
  ["🗂️", "Understand the data", "7 CSV tables: what one row means, keys, joins. ER schema.", "Bach", "data_schema_ER.png"],
  ["🔎", "Select", "Final votes · current Parliament · topic 3.70 / 3.60 → 114 votes.", "Ali", "climate"],
  ["🔢", "Encode", "FOR +1, ABSTENTION 0, AGAINST −1, absence left empty.", "Ali", "cmv"],
  ["📈", "Analyse", "4.1 group vs country + PCA map · 4.2 unity · 4.3 heatmap · 4.4 division.", "Ali · Bach (PCA)", "figures/*.png"],
  ["🖼️", "Check & share", "Re-run with one vote per law; poster, this dashboard, presentation.", "Bach · Keyhan · all", "poster + demo"],
];
const PEOPLE = [
  ["A", "Ali", "Analysis lead", "#1f4fbf", ["Analysis notebook: selection, encoding, the four analyses and their charts", "Methodology tables", "Consistency check notebook ↔ poster"]],
  ["K", "Keyhan", "Research & storytelling", "#e0a400", ["Project idea and topic choice (climate & energy)", "Problem statement and sub-questions", "Background on the EP and its groups; presentation script"]],
  ["B", "Bach", "Data model & design", "#2f9e6e", ["Data model and schema of the HowTheyVote tables", "Data analysis report; MEP map (PCA) script", "Poster design and layout"]],
];
const CODE = [
  ["Select", `# A climate vote = at least one topic code starting with 3.70 or 3.60
is_climate = oeil_subject_votes["oeil_subject_code"].str.startswith(("3.70", "3.60"))
climate_ids = oeil_subject_votes.loc[is_climate, "vote_id"].unique()

final_t10 = votes[votes["is_main"] & (votes["timestamp"] >= "2024-07-16")]
climate = final_t10[final_t10["id"].isin(climate_ids)]
print(len(final_t10), len(climate))      # 766 114`,
  "Three filters: final votes only (<code>is_main</code>), the current Parliament, and the official OEIL topic codes. Codes are read as text, otherwise “3.70” becomes 3.7."],
  ["Encode", `cmv = member_votes[member_votes["vote_id"].isin(climate["id"])].copy()

# FOR = +1, ABSTENTION = 0, AGAINST = -1, DID_NOT_VOTE -> NaN (left out)
cmv["value"] = cmv["position"].map({"FOR": 1, "ABSTENTION": 0, "AGAINST": -1}).astype(float)

cmv["member_id"].nunique()               # 744 MEPs
cmv["value"].isna().mean()               # 11.9 % absences`,
  "Numbers make “same position” a simple equality test and feed the PCA map. An absence is not an opinion, so it stays empty."],
  ["Group vs country", `def agreement(data):
    d = data.dropna(subset=["value"]).copy()
    def count(*cols):                      # MEPs per (vote, cols)
        return d.groupby(["vote_id", *cols], observed=True)["member_id"].transform("size")

    voted = {"group": count("group_code"), "country": count("country_code"),
             "both": count("group_code", "country_code"), "all": count()}
    same  = {"group": count("group_code", "value"), "country": count("country_code", "value"),
             "both": count("group_code", "country_code", "value"), "all": count("value")}
    share = lambda f: f(same) / f(voted).replace(0, np.nan)

    d["group, other country"] = share(lambda n: n["group"] - n["both"])
    d["country, other group"] = share(lambda n: n["country"] - n["both"])
    d["baseline"] = share(lambda n: n["all"] - n["group"] - n["country"] + n["both"])
    return d[d["group_code"] != "NI"].groupby("member_id")[d.columns[-3:]].mean()`,
  "Counting by subtraction avoids comparing each pair of MEPs (744² × 114). Result: 87% / 60% / 59%."],
  ["PCA map", `table = cmv.pivot_table(index="member_id", columns="vote_id", values="value")
table = table[table.notna().sum(axis=1) > table.shape[1] / 2]   # 705 MEPs x 114 votes
X = table.fillna(0).values

Xc = X - X.mean(axis=0)                     # centre each vote
U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
P = Xc @ Vt[:2].T                           # 2 coordinates per MEP
ev = S**2 / (S**2).sum() * 100              # 39% and 18% of the differences`,
  "PCA with plain NumPy: positions come only from the votes; the group colours are added afterwards."],
  ["Unity", `def group_unity(data):
    d = data.dropna(subset=["value"])
    counts = (d.groupby(["group_code", "vote_id", "value"], observed=True)
                .size().unstack(fill_value=0))        # FOR / AGAINST / ABST per group & vote
    return counts.max(axis=1) / counts.sum(axis=1)    # biggest camp / all who voted

unity = group_unity(cmv).groupby("group_code").mean()  # Greens 97% ... PfE 87%`,
  "One number per group and vote, then an average. Non-attached MEPs are kept only as a comparison (62%)."],
  ["Who with whom", `counts = (d.groupby(["vote_id", "group_code", "position"], observed=True)
            .size().unstack(fill_value=0))
positions = counts.idxmax(axis=1).unstack()            # one position per group per vote

order = ["GUE_NGL", "GREEN_EFA", "SD", "RENEW", "EPP", "ECR", "PFE", "ESN"]
same = [[(positions[a] == positions[b]).mean() * 100 for b in order] for a in order]

(pos_climate["EPP"] == pos_climate["ESN"]).mean()      # 0.51  (other topics: 0.22)`,
  "Each group's majority position, then the share of votes where two groups match: the heatmap."],
  ["Division", `sizes = final_t10.set_index("id")[["count_for", "count_against"]]
winners, losers = sizes.max(axis=1), sizes.min(axis=1)

def division_stats(ids):
    m = sizes.index.isin(ids)
    return winners[m].sum() / (winners[m].sum() + losers[m].sum()) * 100

division_stats(climate["id"])        # 78.6 %
division_stats(other_votes)          # 82.2 %`,
  "Totals over all votes of a domain, so big votes weigh by the number of MEPs. Domains come from OEIL codes (3.10 agriculture, 6.10 foreign policy…)."],
];
function highlight(src) {
  const re = /(#[^\n]*)|("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')|\b(def|return|for|in|if|else|import|as|from|lambda|and|or|not|None|True|False)\b|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_][A-Za-z0-9_]*)(?=\()/g;
  let out = "", last = 0, m;
  while ((m = re.exec(src))) {
    out += esc(src.slice(last, m.index));
    const cls = m[1] ? "c" : m[2] ? "s" : m[3] ? "k" : m[4] ? "n" : "f";
    out += `<span class="tk-${cls}">${esc(m[0])}</span>`;
    last = re.lastIndex;
  }
  return out + esc(src.slice(last));
}
let codeIdx = 0;
function drawCode() {
  $("#code-tabs").innerHTML = CODE.map(([n], i) => `<button class="${i === codeIdx ? "on" : ""}" data-i="${i}">${i + 1}. ${n}</button>`).join("");
  $("#code-pre").innerHTML = highlight(CODE[codeIdx][1]);
  $("#code-why").innerHTML = "💡 " + CODE[codeIdx][2];
  $("#code-file").textContent = `climate_analysis.ipynb · ${CODE[codeIdx][0]}`;
}
function drawWork() {
  $("#flow").innerHTML = FLOW.map(([ic, t, p, who, out], i) => `<div class="fstep"><div class="ic">${ic}</div><h4>${i + 1}. ${t}</h4><p>${p}</p><div class="out">${out}</div><div class="who">👤 ${who}</div></div>`).join("");
  $("#people").innerHTML = PEOPLE.map(([l, n, r, c, items]) => `<div class="person"><div class="avatar" style="background:${c}">${l}</div><div><h4>${n}</h4><div class="role">${r}</div><ul>${items.map((x) => `<li>${x}</li>`).join("")}</ul></div></div>`).join("");
  drawCode();
  $("#code-tabs").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) { codeIdx = +b.dataset.i; drawCode(); } });
  $("#copy").addEventListener("click", async () => {
    try { await navigator.clipboard.writeText(CODE[codeIdx][1]); $("#copy").textContent = "Copied ✓"; } catch { $("#copy").textContent = "Select & copy"; }
    setTimeout(() => ($("#copy").textContent = "Copy"), 1500);
  });
}

/* ================================================================ wiring */
function drawResponsive() { drawHemi(); drawScatter(); drawPCA(); drawHeat(); drawStrip(); drawTopics(); drawUnity(); drawDivision(); }
function init() {
  hemiLegend(); drawFunnel(); drawSchema(); drawTypes(); drawAgree(); drawUnityEx(); drawPair(); drawMajority();
  drawChips(); drawVList(); drawVDetail(); drawWork();
  const setCountry = countryOptions();
  drawResponsive();

  seg("#topic-seg", (v) => { topicMode = v; drawTopics(); });
  seg("#agree-seg", (v) => { agreeMode = v; drawAgree(); });
  seg("#unity-seg", (v) => { unityMode = +v; drawUnity(); });
  seg("#heat-seg", (v) => { heatMode = v; drawHeat(); });
  seg("#vsort", (v) => { vSort = v; drawVList(); });
  seg("#map-seg", (v) => {
    mapMode = v; $("#country-b").style.display = v === "country" ? "" : "none"; $("#map-chips").style.display = v === "country" ? "none" : "";
    if (v === "country" && !country) setCountry("FRA"); else drawPCA();
  });
  $("#map-chips").addEventListener("click", (e) => {
    const b = e.target.closest("[data-g]"); if (!b) return;
    const g = b.dataset.g; hiddenG.has(g) ? hiddenG.delete(g) : hiddenG.add(g); drawChips(); drawPCA();
  });
  $("#mep-names").innerHTML = E.meps.filter((m) => m.x != null).map((m) => `<option value="${esc(m.n)}">`).join("");
  $("#mep-search").addEventListener("input", (e) => {
    const q = e.target.value.trim().toLowerCase();
    found = q.length < 3 ? null : E.meps.find((m) => m.x != null && m.n.toLowerCase() === q) || E.meps.find((m) => m.x != null && m.n.toLowerCase().includes(q)) || null;
    drawPCA();
  });
  $("#heat").addEventListener("click", (e) => { const c = e.target.closest(".hc"); if (!c) return; pair = [+c.dataset.i, +c.dataset.j]; drawHeat(); drawPair(); });
  $("#strip").addEventListener("click", (e) => { const c = e.target.closest(".sv"); if (c) { hideTip(); selectVote(+c.dataset.id, true); } });
  $("#vlist").addEventListener("click", (e) => { const r = e.target.closest(".vrow"); if (r) selectVote(+r.dataset.id); });
  $("#vsearch").addEventListener("input", (e) => { vQuery = e.target.value; drawVList(); });

  let lastW = window.innerWidth, timer;
  window.addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(() => { if (window.innerWidth !== lastW) { lastW = window.innerWidth; drawResponsive(); } }, 150); });

  const links = [...document.querySelectorAll("nav.toc a")];
  const io = new IntersectionObserver((ents) => ents.forEach((en) => {
    if (en.isIntersecting) links.forEach((a) => { const on = a.getAttribute("href") === "#" + en.target.id; a.classList.toggle("on", on); if (on) { const bar = a.parentElement; bar.scrollTo({ left: a.offsetLeft - bar.clientWidth / 2 + a.clientWidth / 2, behavior: "smooth" }); } });
  }), { rootMargin: "-45% 0px -50% 0px" });
  document.querySelectorAll("section.sec").forEach((s) => io.observe(s));
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", init) : init();
})();
