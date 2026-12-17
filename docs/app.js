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

/* ================================================================ DATA */
function drawFunnel() {
  const rows = [["roll-call votes in the data", "#0a1f5c"], ["final votes on a text", "#0b2e8a"], ["since July 2024", "#4a6fd1"], ["on climate and energy", "#f2b705"]];
  const W = [100, 64, 46, 16];   // as on the poster: a funnel, not to scale
  $("#funnel").innerHTML = E.funnel.map((n, i) => `<div class="fb"><div class="fb-bar" style="width:${W[i]}%;background:${rows[i][1]}"></div><b>${fmt(n)}</b><span>${rows[i][0]}</span></div>`).join("");
}

/* ================================================================ Q1 */
let agreeMode = "all";
function drawAgree() {
  const a = E.agree[agreeMode];
  const rows = [["Group colleagues <br>from other countries", a.g, "#0b2e8a"], ["Compatriots <br>from other groups", a.c, "#c8ccd6"], ["MEPs who share <br>neither (baseline)", a.b, "#c8ccd6"]];
  $("#agree").innerHTML = rows.map(([l, v, col], i) => `<div class="ag-row">
     <div class="ag-l">${l}</div>
     <div class="ag-t" data-tip="${esc(`<b>${pct(v, 1)}</b> took the same position<br><span class='m'>average over ${E.agree.n} MEPs</span>`)}">
       <div class="ag-f" style="width:${v}%;background:${col}"><span style="color:${i ? "#1a1a1a" : "#fff"}">${pct(v)}</span></div><div class="ag-r">${100 - v > 25 ? pct(100 - v) + " different" : ""}</div></div></div>`).join("")
    ;
}
let country = "";
function countryOptions() {
  const cs = [...new Set(E.meps.map((m) => m.c))].filter((c) => C[c]).sort((a, b) => cname(a).localeCompare(cname(b)));
  const opts = cs.map((c) => `<option value="${c}">${flag(c)} ${cname(c)} (${E.meps.filter((m) => m.c === c && m.x != null).length})</option>`).join("");
  $("#country-b").innerHTML = opts;
  const on = (v) => { country = v; if (v) $("#country-b").value = v; drawPCA(); };
  $("#country-b").addEventListener("change", (e) => on(e.target.value));
  return on;
}
function mepTip(m) {
  return `<b>${esc(m.n)}</b><br>${flag(m.c)} ${cname(m.c)} · ${esc(G[m.g].s)}` + (m.ag != null ? `<br><span class='m'>agrees with group ${pct(m.ag)} · with country ${pct(m.ac)}</span>` : "");
}
let mapMode = "group", hiddenG = new Set(), found = null;
function drawPCA() {
  const el = $("#pca"), w = el.clientWidth || 800, h = el.clientHeight > 150 ? el.clientHeight : Math.round(narrow() ? w * 1.0 : Math.min(w * 0.56, 560));
  const pts = E.meps.filter((p) => p.x != null);
  const m = { l: 10, r: 10, t: 10, b: 30 };
  const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (w - m.l - m.r), Y = (v) => m.t + (1 - (v - y0) / (y1 - y0)) * (h - m.t - m.b);
  const r = narrow() ? 2.7 : 3.6;
  const s = [svgOpen(w, h)];
  s.push(`<rect x="0" y="0" width="${w}" height="${h - m.b + 6}" rx="4" fill="#fafbfc"/>`);
  const cmode = mapMode === "country" && country;
  const order = cmode ? [...pts].sort((a, b) => (a.c === country) - (b.c === country)) : pts;
  order.forEach((p) => {
    let fill = G[p.g].c, op = 0.85, rr = r, stroke = "none";
    if (hiddenG.has(p.g)) { op = 0.07; }
    if (cmode) { if (p.c === country) { rr = r + 2.2; stroke = "#fff"; } else { fill = "#d5d8de"; op = 0.55; rr = r * 0.8; } }
    s.push(`<circle cx="${X(p.x).toFixed(1)}" cy="${Y(p.y).toFixed(1)}" r="${rr}" fill="${fill}" fill-opacity="${op}" stroke="${stroke}" stroke-width="1.3" data-tip="${esc(mepTip(p))}"/>`);
  });
  if (!cmode) {
    ALLG.filter((g) => g !== "NI" && !hiddenG.has(g)).forEach((g) => {
      const q = pts.filter((p) => p.g === g); if (!q.length) return;
      const mx = q.reduce((a, p) => a + p.x, 0) / q.length, my = q.reduce((a, p) => a + p.y, 0) / q.length;
      const off = { PFE: [-22, -16], ESN: [10, 0] }[g] || [0, 0];
      s.push(`<text x="${X(mx) + off[0]}" y="${Y(my) - 14 + off[1]}" text-anchor="middle" font-weight="600" font-size="${narrow() ? 11.5 : 13.5}" fill="#1a1a1a" paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round" pointer-events="none">${esc(G[g].s)}</text>`);
    });
  }
  if (found) {
    const p = pts.find((q) => q.id === found.id);
    if (p) s.push(`<circle cx="${X(p.x)}" cy="${Y(p.y)}" r="11" fill="none" stroke="#1a1a1a" stroke-width="2.5"/><text x="${X(p.x)}" y="${Y(p.y) - 16}" text-anchor="middle" font-weight="700" font-size="12.5" fill="#1a1a1a" paint-order="stroke" stroke="#fff" stroke-width="4">${esc(p.n)} ${flag(p.c)}</text>`);
  }
  s.push(`<text x="${m.l + 4}" y="${h - 8}" font-size="12" fill="#4a4f5c">← votes like the left</text><text x="${w - m.r - 4}" y="${h - 8}" font-size="12" fill="#4a4f5c" text-anchor="end">votes like the right →</text>`);
  el.innerHTML = s.join("") + "</svg>";
  if (cmode) {
    const q = pts.filter((p) => p.c === country), by = {};
    q.forEach((p) => (by[p.g] = (by[p.g] || 0) + 1));
    $("#map-note").innerHTML = `<b>${flag(country)} ${cname(country)}</b>: ${q.length} MEPs spread over <b>${Object.keys(by).length} groups</b> — ` +
      ALLG.filter((g) => by[g]).map((g) => `${esc(G[g].s)} ${by[g]}`).join(" · ") + `. Same passport, opposite ends of the map.`;
  } else {
    $("#map-note").innerHTML = `Close dots vote alike. Each group forms its own cluster, from The Left to ESN. Switch to <b>By country</b>: one country's MEPs are spread across the whole map.`;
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
    return hbar({ label: esc(G[g].s), value: v, color: g === "NI" ? "#c8ccd6" : "#0b2e8a", text: pct(v), tipHtml: t, muted: g === "NI" });
  }).join("") + "</div>";
}
/* ================================================================ Q3 */
let heatMode = "climate", pair = [4, 7];
function drawHeat() {
  const el = $("#heat"), n = ORDER.length, lw = narrow() ? 64 : 84, top = narrow() ? 60 : 74;
  const byH = el.clientHeight > 200 ? lw + 4 + Math.floor((el.clientHeight - top - 18) / n) * n : 9999;
  const w = Math.min(el.clientWidth || 520, 560, byH), cell = Math.floor((w - lw - 4) / n), h = top + cell * n + 4;
  const s = [svgOpen(w, h, `style="max-width:${w}px;margin:0 auto"`)];
  const M = E.heat.climate, O = E.heat.other;
  ORDER.forEach((g, j) => s.push(`<text transform="translate(${lw + cell * j + cell / 2 + 4} ${top - 8}) rotate(-40)" font-size="${narrow() ? 10.5 : 12}" fill="#4a4f5c" font-weight="600">${esc(G[g].s)}</text>`));
  ORDER.forEach((a, i) => {
    s.push(`<text x="${lw - 8}" y="${top + cell * i + cell / 2 + 4}" font-size="${narrow() ? 10.5 : 12}" fill="#4a4f5c" font-weight="600" text-anchor="end">${esc(G[a].s)}</text>`);
    ORDER.forEach((b, j) => {
      const x = lw + cell * j, y = top + cell * i;
      if (i === j) { s.push(`<rect x="${x + 1}" y="${y + 1}" width="${cell - 2}" height="${cell - 2}" rx="2" fill="#f4f5f7"/>`); return; }
      let v, fill;
      if (heatMode === "diff") {
        v = M[i][j] - O[i][j]; const t = Math.min(1, Math.abs(v) / 40);
        fill = v >= 0 ? mix("#f1f2f5", "#1d4fb8", t) : mix("#f1f2f5", "#d4511f", t);
      } else { v = (heatMode === "climate" ? M : O)[i][j]; fill = mix("#eef1f7", "#0b2e8a", Math.max(0, (v - 15) / 85)); }
      const sel = (pair[0] === i && pair[1] === j) || (pair[0] === j && pair[1] === i);
      const txt = heatMode === "diff" ? (v > 0 ? "+" : "") + Math.round(v) : Math.round(v);
      const tt = `<b>${esc(G[a].s)} &amp; ${esc(G[b].s)}</b><br>Climate: ${pct(M[i][j])} · Other topics: ${pct(O[i][j])}<br><span class='m'>difference ${(M[i][j] - O[i][j] > 0 ? "+" : "") + Math.round(M[i][j] - O[i][j])} points</span>`;
      s.push(`<g class="hc" data-i="${i}" data-j="${j}" data-tip="${esc(tt)}" style="cursor:pointer"><rect x="${x + 1}" y="${y + 1}" width="${cell - 2}" height="${cell - 2}" rx="2" fill="${fill}" ${sel ? 'stroke="#1a1a1a" stroke-width="2.5"' : ""}/>` +
        `<text x="${x + cell / 2}" y="${y + cell / 2 + 4.5}" text-anchor="middle" font-size="${cell < 40 ? 11 : 13.5}" font-weight="${sel ? 800 : 600}" fill="${lum(fill) < 0.5 ? "#fff" : "#1a1a1a"}" pointer-events="none">${txt}</text></g>`);
    });
  });
  el.innerHTML = s.join("") + "</svg>";
  const notes = {
    climate: "Darker = more often together. Left &amp; centre (The Left → Renew) vs right (ECR, PfE, ESN), with the EPP in between. Switch to <b>Other topics</b>: the EPP moves away from ESN.",
    other: "On the 652 other final votes, the EPP is closer to the centre-left and far from ESN (22% instead of 51%).",
    diff: "Blue = together <b>more</b> often on climate than on other topics; orange = <b>less</b>. The EPP moves right: +29 points with ESN, −17 with the Greens.",
  };
  $("#heat-note").innerHTML = notes[heatMode];
}
/* ================================================================ Q4 */
function drawDivision() {
  const short = { "Environment and energy": "Climate & energy", "Foreign and security policy": "Foreign & security", "Relations with other countries": "External relations", "Information and communication": "Info. & communication" };
  $("#division").innerHTML = `<div class="hbars" style="--lw:${narrow() ? 118 : 150}px">` + E.division.map((d) => {
    const cl = d.name === "Environment and energy", ot = d.name === "All other topics";
    return hbar({ label: esc(short[d.name] || d.name), value: d.won, color: cl ? "#0b2e8a" : ot ? "#5c6170" : "#c8ccd6", text: pct(d.won), bold: cl || ot, tipHtml: `<b>${esc(d.name)}</b><br>${d.votes} final votes · ${pct(d.won, 1)} on the winning side` });
  }).join("") + `</div><div class="note">Bars start at 0. The differences are small: 77% to 88%.</div>`;
}
/* ================================================================ wiring */
function drawResponsive() { drawPCA(); drawActive(); }
let activeQ = 0;
function drawActive() { [drawAgree, drawUnity, drawHeat, drawDivision][activeQ](); }
function setQ(q) {
  activeQ = q;
  document.querySelectorAll("#qlist [data-q]").forEach((b) => b.classList.toggle("on", +b.dataset.q === q));
  document.querySelectorAll(".pane").forEach((p) => p.classList.toggle("on", +p.dataset.q === q));
  drawActive();
}
function init() {
  drawFunnel();
  const setCountry = countryOptions();
  drawResponsive();

  $("#qlist").addEventListener("click", (e) => { const b = e.target.closest("[data-q]"); if (b) setQ(+b.dataset.q); });
  seg("#heat-seg", (v) => { heatMode = v; drawHeat(); });
  seg("#map-seg", (v) => {
    mapMode = v; $("#country-b").hidden = v !== "country";
    if (v === "country" && !country) setCountry("FRA"); else drawPCA();
  });

  let lastW = window.innerWidth, lastH = window.innerHeight, timer;
  window.addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(() => {
    const big = window.innerWidth >= 1100;   // on desktop the tiles follow the window height too
    if (window.innerWidth !== lastW || (big && window.innerHeight !== lastH)) { lastW = window.innerWidth; lastH = window.innerHeight; drawResponsive(); }
  }, 150); });

  const showView = (v) => {
    if (!["findings", "data"].includes(v)) v = "findings";
    document.querySelectorAll(".view").forEach((el) => el.classList.toggle("on", el.id === "v-" + v));
    document.querySelectorAll("#viewtabs button").forEach((b) => b.classList.toggle("on", b.dataset.v === v));
    if (v === "findings") drawResponsive();
    if (location.hash.slice(1) !== v) history.replaceState(null, "", "#" + v);
  };
  $("#viewtabs").addEventListener("click", (e) => { const b = e.target.closest("button"); if (b) showView(b.dataset.v); });
  window.addEventListener("hashchange", () => showView(location.hash.slice(1)));
  showView(location.hash.slice(1));
  window.addEventListener("load", () => { drawResponsive(); setTimeout(drawResponsive, 300); });
  requestAnimationFrame(() => requestAnimationFrame(drawResponsive));
  if (window.ResizeObserver) {            // redraw the map and the active chart when their tile changes size
    let rT; const ro = new ResizeObserver(() => { clearTimeout(rT); rT = setTimeout(() => { drawPCA(); drawActive(); }, 80); });
    ro.observe($("#pca")); ro.observe($(".tile-find"));
  }
  if (document.fonts) document.fonts.ready.then(drawResponsive);
}
document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", init) : init();
})();
