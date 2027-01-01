const $ = id => document.getElementById(id), D = DATA, fmt = n => n.toLocaleString("en-IN" === navigator.language ? "en-IN" : "en-GB");
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
$("lead").textContent = `In ${fmt(D.matches)} T20 matches, the team that won the toss won ${D.tosswin[0]}% of the time. TossWise shows which grounds favour chasing and when a captain should stop guessing.`;
$("stats").innerHTML = [[`${D.test.followed[0]}%`, "of matches won when the captain chose what the rule suggested"], [`${D.test.against[0]}%`, "won when the captain chose the opposite"], [`${D.test.share}%`, "of tosses went against the rule, 2019 to 2026"]].map(([a, b]) => `<div><b>${a}</b><span>${b}</span></div>`).join("");
$("upd").textContent = `Data to ${D.updated}.`;

const C = D.checks, sg = v => (v > 0 ? "+" : "") + v.toFixed(1), flat = Object.entries(C.years).filter(([, v]) => Math.abs(v) < 1.5).map(([y]) => y);
$("adj").textContent = `After adjusting for team strength, the gap between following and ignoring the rule was ${C.adjusted} points (p = ${C.p}).`;
$("weak").textContent = `It is unproven in women's matches (gap ${sg(C.groups.women[0])}, plus or minus ${C.groups.women[1]}) and when it says to bat first (${sg(C.groups.says_bat[0])}, plus or minus ${C.groups.says_bat[1]}).`;
$("yrs").textContent = `The gap moves around from year to year${flat.length ? `. It was close to zero in ${flat.join(" and ")}` : ""}.`;
$("all").textContent = `Across all matches, the rule's overall gain of ${C.overall[0]} points could ${C.overall[0] <= C.overall[1] ? "still be chance" : "be small"} (95% range: ${(C.overall[0] - C.overall[1]).toFixed(1)} to ${(C.overall[0] + C.overall[1]).toFixed(1)}).`;

/* ---- decision, kept as a pure function so it can be tested ---- */
function decide(p) { const edge = Math.abs(p - 50); return { side: p > 50 ? "field" : "bat", edge: +edge.toFixed(1), level: edge >= 4 ? "clear" : edge >= 2 ? "lean" : "close" }; }

function showCall() {
  const L = D.leagues[$("lg").value], g = L.grounds[$("gr").value]; if (!g) return;
  const [name, n, w, p, r, f] = g, d = decide(p), lo = p - r, hi = p + r, x = v => Math.max(0, Math.min(100, (v - 35) / 30 * 100));
  const head = d.level === "close" ? "Too close to call" : d.side === "field" ? "Field first" : "Bat first";
  const tag = { clear: "Clear edge", lean: "Small lean", close: "No real edge" }[d.level];
  const why = d.level === "close" ? "Past results here don't favour either choice. Go with the pitch, the dew and your bowlers." : `Expected win chance for the side that ${d.side === "field" ? "chases" : "bats first"}: ${(50 + d.edge).toFixed(1)}%.`;
  const notes = []; if (d.level !== "close" && d.side === "bat") notes.push("Past 'bat first' calls have not beaten captains. Treat this as a weak hint."); if (L.women && d.level !== "close") notes.push("In women's matches this rule has not beaten captains so far.");
  $("out").innerHTML = `<span class="tag">${tag}</span><div class="call" style="color:${d.level === "close" ? "var(--ink)" : d.side === "field" ? "#1d5fb0" : "#b8431a"}">${head}</div><p style="margin:8px 0 0">${why}</p><div class="bar" role="img" aria-label="Chance the chasing team wins: ${p} percent, 90 percent range ${lo.toFixed(1)} to ${hi.toFixed(1)}"><i style="left:${x(lo)}%;width:${x(hi) - x(lo)}%;background:var(--grey)"></i><u style="left:calc(${x(p)}% - 2px)"></u></div><div class="scale"><span>35% (bat first)</span><span>50%</span><span>65% (field first)</span></div><p style="margin:12px 0 0;color:var(--mut)">Chasing teams won ${w} of ${n} matches at ${esc(name)}. After allowing for sample size, their chance is ${p}% (90% range ${lo.toFixed(1)} to ${hi.toFixed(1)}). Captains here chose to field ${f}% of the time.</p>${notes.map(t => `<div class="note">${t}</div>`).join("")}`;
}
D.leagues.forEach((l, i) => $("lg").add(new Option(l.name, i)));
$("lg").onchange = () => { $("gr").innerHTML = ""; D.leagues[$("lg").value].grounds.forEach((g, i) => $("gr").add(new Option(`${g[0]} (${g[1]} matches)`, i))); showCall(); };
$("gr").onchange = showCall; $("lg").onchange();

/* ---- game ---- */
let k = 0, me = 0, rule = 0, cap = 0, done = 0;
const nm = c => c === "field" ? "field first" : "bat first";
function ask() {
  const m = D.replay[k % D.replay.length];
  $("game").innerHTML = `<span class="tag">${esc(m.lg)}, ${m.d}</span><p style="font-size:20px;margin:6px 0 16px"><b>${esc(m.a)}</b> won the toss against <b>${esc(m.b)}</b> at ${esc(m.g)}. What do you do?</p><button data-c="bat">Bat first</button> <button data-c="field">Field first</button>${board()}`;
  $("game").querySelectorAll("button").forEach(b => b.onclick = () => reveal(m, b.dataset.c));
}
const board = () => done ? `<div class="score"><span>You <b>${me}</b></span><span>Rule <b>${rule}</b></span><span>Captains <b>${cap}</b></span><span>out of <b>${done}</b></span></div>` : "";
function reveal(m, c) {
  const best = m.won ? m.cap : m.cap === "field" ? "bat" : "field"; done++; me += c === best; rule += m.rule === best; cap += m.cap === best; k++;
  $("game").innerHTML = `<span class="tag">${esc(m.lg)}, ${m.d}</span><p style="font-size:20px;margin:6px 0 8px">The side that chose to <b>${nm(best)}</b>, or was made to, won. ${c === best ? "Good call." : "Not this time."}</p><p style="margin:0 0 16px;color:var(--mut)">${esc(m.a)} chose to ${nm(m.cap)} and ${m.won ? "won" : "lost"}. The rule said ${nm(m.rule)} (${m.p}%). One match proves little, so keep going.</p><button class="p">Next toss</button>${board()}`;
  $("game").querySelector("button").onclick = ask; $("game").querySelector("button").focus();
}
ask();

/* ---- evidence chart ---- */
(function () {
  const small = innerWidth < 760, W = small ? 400 : 960, rowH = small ? 118 : 92, X0 = small ? 24 : 270, X1 = small ? 330 : 930, x = v => X0 + (v - 40) / 20 * (X1 - X0), H = D.bands.length * rowH + 40; let s = "";
  [40, 45, 50, 55, 60].forEach(t => s += `<line x1="${x(t)}" x2="${x(t)}" y1="6" y2="${H - 34}" stroke="${t === 50 ? "#8a93a8" : "#e3e7f0"}"/><text x="${x(t)}" y="${H - 12}" text-anchor="middle" font-size="14" fill="#56607a">${t}%</text>`);
  D.bands.forEach((b, i) => {
    const y = i * rowH + (small ? 76 : 46), ly = small ? y - 50 : y - 4, [a, c] = b.name.split(" ("); s += `<text x="0" y="${ly}" font-size="17" font-weight="600" fill="#14213d">${a}</text><text x="0" y="${ly + (small ? 18 : 21)}" font-size="14" fill="#56607a">${c.replace(")", "")}, ${fmt(b.n)} matches</text>`;
    [["followed", "#2a78d6", -14, "Followed the rule"], ["against", "#eb6834", 14, "Went against it"]].forEach(([key, col, dy, t]) => { const [v, e, n] = b[key]; s += `<g class="pt" data-t="${t}: won ${v}% of ${fmt(n)} matches (95% range ${(v - e).toFixed(1)} to ${(v + e).toFixed(1)})"><rect x="${x(v - e) - 8}" y="${y + dy - 13}" width="${x(v + e) - x(v - e) + 70}" height="26" fill="transparent"/><line x1="${x(v - e)}" x2="${x(v + e)}" y1="${y + dy}" y2="${y + dy}" stroke="${col}" stroke-width="2"/><circle cx="${x(v)}" cy="${y + dy}" r="7" fill="${col}" stroke="#fff" stroke-width="2"/><text x="${x(v + e) + 8}" y="${y + dy + 5}" font-size="15" font-weight="600" fill="#14213d">${v}%</text></g>`; });
  });
  $("chart").innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Toss winner win rate when following or ignoring the rule, by size of edge">${s}</svg>`;
  const tip = $("tip"); document.querySelectorAll(".pt").forEach(g => { g.onmousemove = e => { tip.textContent = g.dataset.t; tip.style.display = "block"; tip.style.left = Math.min(e.clientX + 14, innerWidth - 270) + "px"; tip.style.top = e.clientY + 14 + "px"; }; g.onmouseleave = () => tip.style.display = "none"; });
})();
$("teams").innerHTML = `<tr><th>Team</th><th class="n">Tosses won</th><th class="n">Went against the rule</th></tr>` + D.teams.map(t => `<tr><td>${esc(t[0])}</td><td class="n">${t[1]}</td><td class="n">${t[2]}%</td></tr>`).join("");

/* ---- IPL playoffs ---- */
(function () {
  const f = PLAYOFFS.field, W = 900, L = 190, R = 90, x = v => L + v / 100 * (W - L - R); let s = "";
  [0, 25, 50, 75, 100].forEach(v => { s += `<line x1="${x(v)}" x2="${x(v)}" y1="8" y2="122" stroke="#dde2ec"/><text x="${x(v)}" y="142" text-anchor="middle" font-size="14" fill="#56607a">${v}%</text>`; });
  [["Playoffs", f.playoffs, "#2a78d6"], ["League matches", f.league, "#8a93a8"]].forEach(([n, d, c], i) => { const y = 20 + i * 52;
    s += `<text x="0" y="${y + 15}" font-size="16" font-weight="600" fill="#14213d">${n}</text><text x="0" y="${y + 33}" font-size="13" fill="#56607a">${d[3].toLocaleString()} matches</text><rect x="${L}" y="${y}" width="${x(d[0]) - L}" height="32" rx="4" fill="${c}"/><line x1="${x(d[1])}" x2="${x(d[2])}" y1="${y + 16}" y2="${y + 16}" stroke="#14213d" stroke-width="2"/><text x="${x(d[2]) + 10}" y="${y + 22}" font-size="17" font-weight="700" fill="#14213d">${Math.round(d[0])}%</text>`; });
  $("po").innerHTML = `<svg viewBox="0 0 ${W} 150" role="img" aria-label="Toss winner chose to field in ${f.playoffs[0]}% of playoff matches and ${f.league[0]}% of league matches">${s}</svg>`;
  $("po1").textContent = `Within the same seasons, captains fielded first ${Math.abs(f.gap)} points ${f.gap < 0 ? "less" : "more"} often in playoffs. Chance alone could easily cause that (p = ${f.p.toFixed(2)}).`;
  $("po2").textContent = `With only ${f.playoffs[3]} playoff matches, a difference smaller than about 16 points could stay hidden.`;
})();
