/* Dad's Training. One file, no build step. His logs live under KEY in
   localStorage; the program lives in program.js and can change freely. */
{
const VERSION = '1.0.0', KEY = 'dad-state-v1';
const PREVIEW = !/github\.io$|^localhost$|tannerholman/.test(location.hostname);
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt() + ';');
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const EASE = 'cubic-bezier(.2,.9,.25,1)';

/* ---- state ---- */
const fresh = () => ({ v: 1, log: [], goals: {}, theme: '', active: null });
let S = fresh(), stored = true;
try { S = { ...fresh(), ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch (e) { stored = false; }
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { if (stored) toast('This browser isn’t saving. Copy a backup in Settings.'); stored = false; } };
const pad = (n) => String(n).padStart(2, '0');
const iso = (d) => { d = new Date(d); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
const day0 = (s) => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d, 12); };
const plus = (d, n) => { d = new Date(d); d.setDate(d.getDate() + n); return d; };
const monday = (d) => plus(d, -((new Date(d).getDay() + 6) % 7));
const today = () => iso(Date.now());
const DAYS = PROGRAM.days, isGym = (k) => k !== 'home';
const unitOf = (m) => m.unit || 'reps';
const target = (m) => `${m.sets} × ${m.reps}${m.unit ? ' ' + m.unit : ''}${m.side ? ', each side' : ''}`;
const lastOf = (id) => { for (let i = S.log.length - 1; i >= 0; i--) { const e = S.log[i].moves[id]; if (e) return e; } return null; };
const logged = (date, gym) => S.log.some((l) => l.d === date && isGym(l.day) === gym);
const weekCount = (gym, ref = Date.now()) => { const a = iso(monday(ref)), b = iso(plus(monday(ref), 6)); return new Set(S.log.filter((l) => isGym(l.day) === gym && l.d >= a && l.d <= b).map((l) => l.d)).size; };
const nextGym = () => { const ks = Object.keys(DAYS).filter(isGym), l = [...S.log].reverse().find((x) => isGym(x.day)); return l ? ks[(ks.indexOf(l.day) + 1) % ks.length] : ks[0]; };
const anyDone = (a) => a && Object.values(a.moves).some((m) => m.r.some((x) => x != null));

function begin(day) {
  if (S.active && S.active.day === day) return;
  if (anyDone(S.active)) commit();
  const moves = {};
  for (const m of DAYS[day].moves) { const p = lastOf(m.id); moves[m.id] = { w: m.load ? (p ? p.w : null) : undefined, n: p ? p.r[0] : m.reps, r: Array(m.sets).fill(null) }; }
  S.active = { day, last: Date.now(), moves }; save();
}
function commit() {
  const a = S.active; if (!anyDone(a)) { S.active = null; save(); return; }
  const moves = {};
  for (const id in a.moves) { const r = a.moves[id].r.filter((x) => x != null); if (r.length) { moves[id] = { r }; if (a.moves[id].w != null) moves[id].w = a.moves[id].w; } }
  S.log.push({ d: iso(a.last), day: a.day, moves }); S.log.sort((x, y) => x.d < y.d ? -1 : x.d > y.d ? 1 : 0);
  S.active = null; save();
}
// Left open and forgotten: it files itself under the day he trained.
if (S.active && Date.now() - S.active.last > 10 * 36e5) commit();

/* ---- drawings ---- */
const I = { down: 'M6 9l6 6 6-6', right: 'M9 5l7 7-7 7', check: 'M5 12.5l4.5 4.5L19 7.5', minus: 'M5 12h14', plus: 'M12 5v14M5 12h14',
  gear: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.500v5M9 14.500v5', home: 'M4 11.500L12 5l8 6.500M6.500 10v9h11v-9', chart: 'M5 19V11M12 19V5M19 19v-6' };
const ic = (n) => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="${I[n]}"/></svg>`;
// An original gator, facing the day's name. Body first, then jaw, teeth,
// legs, and the ridge running back along his tail.
const BODY = 'M8 56C7 50.500 10 47 14.500 47C17.500 43.500 22.500 44 24.500 47.500C34 47.500 43 46.500 49 43C50.500 34.500 62.500 32.500 66.500 41C74 41.500 84 38 96 36C116 33 136 37 150 45.500C166 54.500 180 52 187.500 39C190 35 195.500 36 195 41.500C193.500 58 180 71 158 72.500C140 77 100 78 84 74C75 73.500 68 71.500 62 69.500C46 72.500 26 70.500 14 66.500C9.500 64.500 8 60.500 8 56Z';
const LEGS = ['M84 60C77 67 80 77 75.500 82.500C72.500 87 77 88.500 82 88.500H92C95 88.500 95 85.500 92.500 84C92.500 77 98 72 99.500 66', 'M133 57C123 65 130 76 125.500 82.500C122.500 87 127 88.500 132 88.500H143C146 88.500 146 85.500 143.500 84C143.500 77 151 72 151.500 62'];
const RIDGE = [[80, 40], [91, 37], [102, 35.2], [113, 34.8], [124, 35.8], [135, 38.6], [146, 43.2], [157, 48.6], [168, 50.4], [178, 47.6]];
const LINES = ['M11.500 60C26 62.500 42 62 54 57.500C58 56 61.500 57 63 60', 'M19 61.300L21.600 65.800L24.200 61.700M31 62L33.600 66.400L36.200 61.700M43 60.900L45.400 65L47.600 59.700', 'M101 71C116 73.500 130 72 143 67'];
const at = (a, b) => `style="animation-delay:${a.toFixed(2)}s,${(b || a + .5).toFixed(2)}s"`;
const gator = (cls) => `<svg class="gator ${cls || ''}" viewBox="0 0 203 96" aria-hidden="true"><path class="g" pathLength="1" d="M2 91C50 86.500 152 86.500 201 91" ${at(0)}/>
  ${RIDGE.map(([x, y], i) => `<path class="lf" pathLength="1" d="M${x - 4} ${y + 1.5}L${x + 1} ${y - (i > 7 ? 5 : 7)}L${x + 6} ${y + 1.5}" ${at(.62 + i * .045, 1)}/>`).join('')}
  <path class="lf bd" pathLength="1" d="${BODY}" style="animation-delay:.1s,.95s;animation-duration:.85s,.4s"/>${LINES.map((d, i) => `<path class="th${i}" pathLength="1" d="${d}" ${at(.55 + i * .1)}/>`).join('')}${LEGS.map((d, i) => `<path class="lf bd" pathLength="1" d="${d}" ${at(.5 + i * .12, .95)}/>`).join('')}
  <g class="eye"><circle cx="58" cy="42" r="2.900"/><circle cx="57.300" cy="42.300" r="1.350" style="fill:#101c5c"/></g><circle class="ns" cx="16.500" cy="50.500" r="1.150"/></svg>`;
const SUN = '<div class="sky"><div class="sunb"></div></div><svg class="glint" viewBox="0 0 120 44" aria-hidden="true"><path d="M22 6H98"/><path d="M36 19H88"/><path d="M48 32H76"/></svg>';
const scene = () => `<div class="scene">${SUN}</div>`;

/* ---- home ---- */
const hello = () => { const h = new Date().getHours(); return h < 5 ? 'Good evening' : h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening'; };
const longDate = () => new Date().toLocaleDateString(undefined, { weekday: 'long', month: 'long', day: 'numeric' });
const mark = (d) => `<div class="m${logged(d, true) ? ' g' : ''}${logged(d, false) ? ' h' : ''}"></div>`;
function drawHome() {
  const open = S.active && anyDone(S.active) ? S.active.day : null, k = open && isGym(open) ? open : nextGym(), o = Object.keys(DAYS).filter((x) => isGym(x) && x !== k);
  const mon = monday(Date.now()), doneHome = logged(today(), false), g = weekCount(true), h = weekCount(false);
  const label = open === k ? 'In progress' : logged(today(), true) ? 'Done today. Next time' : 'Up next';
  $('#home').innerHTML = `<div class="wrap">
    <div class="top"><div><small>${esc(longDate())}</small><h1>${hello()}, ${esc(PROGRAM.who)}</h1></div><button class="round" data-go="settings" aria-label="Settings">${ic('gear')}</button></div>
    <button class="hero" data-go="${k}">${scene()}${gator()}<div class="tx"><small>${label}</small><h2>${esc(DAYS[k].name)}</h2><small>${esc(DAYS[k].sub)}</small></div><span class="go">${open === k ? 'Continue' : 'Start'}</span></button>
    <div class="rows"><button class="row" data-go="home"><span class="dot${doneHome ? ' on' : ''}">${ic(doneHome ? 'check' : 'home')}</span><span><b>${esc(DAYS.home.name)}</b><span class="d">${doneHome ? 'Done today' : open === 'home' ? 'In progress' : esc(DAYS.home.sub)}</span></span><span class="e">${ic('right')}</span></button></div>
    <div class="wk"><header>This week<span>${g} of ${PROGRAM.gymGoal} gym, ${h} of ${PROGRAM.homeGoal} home</span></header><div class="days">${[...'MTWTFSS'].map((c, i) => { const d = iso(plus(mon, i)); return `<div class="${d === today() ? 't' : ''}">${c}${mark(d)}</div>`; }).join('')}</div>
    <div class="key"><span><i class="m g"></i>Gym</span><span><i class="m h"></i>Home</span></div></div>
    <div class="rows">${o.map((x) => `<button class="row" data-go="${x}"><span><b>${esc(DAYS[x].name)}</b></span><span class="e">${esc(DAYS[x].sub)}${ic('right')}</span></button>`).join('')}<button class="row" data-go="progress"><span><b>Progress</b></span><span class="e">${ic('right')}</span></button></div>
    ${PREVIEW ? `<button class="quiet" data-sample>${S.sample ? 'Preview: clear the sample weeks' : 'Preview: fill in sample weeks'}</button>` : ''}
  </div>`;
}

/* ---- a session ---- */
let view = '';
const fmt = (x) => x == null ? '' : +(+x).toFixed(2);
function setsHTML(m) {
  const a = S.active.moves[m.id];
  return a.r.map((x, i) => `<button class="st${x != null ? ' on' : ''}" data-set="${m.id}:${i}" aria-pressed="${x != null}" aria-label="Set ${i + 1}, ${x ?? a.n} ${unitOf(m)}">${ic('check')}<span>${fmt(x ?? a.n)}</span>${a.r.length < 3 ? `<small>${unitOf(m)}</small>` : ''}</button>`).join('')
    + (m.load ? `<button class="val${a.w == null ? ' add' : ''}" data-ed="${m.id}" aria-label="Change weight or ${unitOf(m)}">${a.w == null ? 'Weight' : `${fmt(a.w)}<small>lb</small>`}</button>` : `<button class="val add" style="min-width:58px;width:58px" data-ed="${m.id}" aria-label="Change ${unitOf(m)}"><svg class="ic" viewBox="0 0 24 24"><path d="${I.gear}"/></svg></button>`);
}
const stepper = (m, f, label, v) => `<div class="stp"><label for="i-${m.id}-${f}">${label}</label><button data-step="${m.id}:${f}:-1" aria-label="Less">${ic('minus')}</button><input id="i-${m.id}-${f}" data-in="${m.id}:${f}" type="text" inputmode="decimal" autocomplete="off" value="${v ?? ''}" placeholder="0"><button data-step="${m.id}:${f}:1" aria-label="More">${ic('plus')}</button></div>`;
function drawDay(day) {
  const D = DAYS[day], a = S.active;
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>${esc(D.name)}</h2><span class="cnt"></span></div><div class="trail">${D.moves.map(() => '<i></i>').join('')}</div></div>
    ${D.moves.map((m) => `<article class="mv" id="m-${m.id}"><button class="hd" data-show="${m.id}" aria-expanded="false"><span class="th${m.clip ? '' : ' no'}">${m.clip ? `<img src="clips/${m.clip}.webp" alt="" width="72" height="72"><i><svg viewBox="0 0 10 12"><path d="M1 1v10l8-5z"/></svg></i>` : ''}</span><span><h3>${esc(m.name)}</h3><p>${target(m)}</p></span><span class="x">${m.clip || m.cue ? ic('down') : ''}</span></button>
      <div class="demo"><div>${m.clip ? `<div class="vid"><img src="clips/${m.clip}.jpg" alt="${esc(m.name)}, shown by a moving figure" loading="lazy"></div>` : ''}${m.cue ? `<p class="cue">${esc(m.cue)}</p>` : ''}</div></div>
      <div class="sets">${setsHTML(m)}</div>
      <div class="edit"><div>${m.load ? stepper(m, 'w', 'Weight, lb', fmt(a.moves[m.id].w)) : ''}${stepper(m, 'n', unitOf(m) === 'sec' ? 'Seconds' : unitOf(m) === 'steps' ? 'Steps' : 'Reps', fmt(a.moves[m.id].n))}</div></div></article>`).join('')}
    <button class="big" data-finish>Finish</button><button class="quiet" data-drop>Discard this session</button></div>`;
  tally();
}
function tally() {
  if (!S.active) return; const ms = DAYS[S.active.day].moves; let c = 0;
  ms.forEach((m, i) => { const ok = S.active.moves[m.id].r.every((x) => x != null); c += ok; $$('.trail i')[i]?.classList.toggle('on', ok); $('#m-' + m.id)?.classList.toggle('done', ok); });
  const e = $('.cnt'); if (e) e.textContent = `${c} of ${ms.length}`;
  $('[data-finish]')?.classList.toggle('full', c === ms.length);
}
const find = (id) => DAYS[S.active.day].moves.find((m) => m.id === id);
// Only touches the numbers, so the button he pressed stays the same element.
function refresh(id) {
  const m = find(id), a = S.active.moves[id], c = $('#m-' + id); if (!c) return;
  $$('.st', c).forEach((b, i) => { const x = a.r[i], on = x != null; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); $('span', b).textContent = fmt(x ?? a.n); b.setAttribute('aria-label', `Set ${i + 1}, ${x ?? a.n} ${unitOf(m)}`); });
  const v = $('.val', c); if (m.load) { v.classList.toggle('add', a.w == null); v.innerHTML = a.w == null ? 'Weight' : `${fmt(a.w)}<small>lb</small>`; }
  tally();
}
function tapSet(id, i) { const a = S.active.moves[id]; a.r[i] = a.r[i] == null ? a.n : null; S.active.last = Date.now(); save(); refresh(id); $('#m-' + id).classList.remove('ed'); if (navigator.vibrate) navigator.vibrate(8); }
// A change after a set is ticked corrects that last set and carries forward.
function change(id, f, v) {
  const a = S.active.moves[id]; v = Math.max(0, v); if (f === 'n') { v = Math.max(1, Math.round(v)); a.n = v; let k = -1; a.r.forEach((x, i) => { if (x != null) k = i; }); if (k >= 0 && k === a.r.length - 1) a.r[k] = v; } else a.w = v || null;
  save(); refresh(id); return f === 'n' ? a.n : a.w;
}

/* ---- the moving figure: it grows out of its picture ---- */
const blobs = {};
const clipURL = (n) => blobs[n] ||= fetch(`clips/${n}.mp4`).then((r) => { if (!r.ok) throw 0; return r.blob(); }).then((b) => URL.createObjectURL(b.type.startsWith('video') ? b : new Blob([b], { type: 'video/mp4' }))).catch(() => { delete blobs[n]; return `clips/${n}.mp4`; });
function show(id) {
  const c = $('#m-' + id), was = c.classList.contains('show');
  $$('.mv.show').forEach((o) => { o.classList.remove('show'); $('.hd', o).setAttribute('aria-expanded', 'false'); const v = $('video', o); if (v) { v.pause(); setTimeout(() => { if (!o.classList.contains('show')) v.remove(); }, 480); } });
  if (was) return;
  const m = find(id), vid = $('.vid', c), th = $('.th', c); c.classList.add('show'); $('.hd', c).setAttribute('aria-expanded', 'true');
  if (!vid) return;
  $('video', vid)?.remove();
  const v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); v.setAttribute('aria-hidden', 'true'); v.style.opacity = 0;
  v.addEventListener('playing', () => { v.style.opacity = 1; }, { once: true });
  vid.append(v); clipURL(m.clip).then((u) => { v.src = u; const p = v.play(); if (p) p.catch((e) => { if (e.name === 'NotAllowedError') { v.controls = true; v.style.opacity = 1; } }); });
  if (!calm()) {
    const T = th.getBoundingClientRect(), V = vid.getBoundingClientRect(), s = T.height / V.height, cut = (V.width - V.height) / 2, box = vid.parentElement;
    box.style.overflow = 'visible'; vid.style.zIndex = 3; vid.style.transformOrigin = '0 0';
    const an = vid.animate([{ transform: `translate(${T.left - V.left - cut * s}px,${T.top - V.top}px) scale(${s})`, clipPath: `inset(0 ${cut}px round 72px)` }, { transform: 'none', clipPath: 'inset(0 0 round 18px)' }], { duration: 460, easing: EASE });
    $('.cue', c)?.animate([{ opacity: 0 }, { opacity: 0, offset: .45 }, { opacity: 1 }], { duration: 520 });
    an.onfinish = () => { box.style.overflow = ''; vid.style.zIndex = ''; };
  }
  setTimeout(() => { const r = c.getBoundingClientRect(), sh = $('#sheet'), b = sh.getBoundingClientRect(); const lo = r.bottom - b.bottom + 24, hi = r.top - b.top - 104; if (lo > 0) sh.scrollBy({ top: Math.min(lo, hi), behavior: calm() ? 'auto' : 'smooth' }); }, 300);
}

/* ---- progress ---- */
function line(pts) {
  if (pts.length < 2) return '<svg viewBox="0 0 118 46" aria-hidden="true"><circle cx="110" cy="23" r="5.500" fill="var(--sun)"/></svg>';
  const t0 = +day0(pts[0].d), t1 = +day0(pts.at(-1).d) || 1, vs = pts.map((p) => p.v), lo = Math.min(...vs), hi = Math.max(...vs);
  const P = pts.map((p, i) => [4 + 106 * (t1 > t0 ? (+day0(p.d) - t0) / (t1 - t0) : i / (pts.length - 1)), hi > lo ? 40 - 34 * (p.v - lo) / (hi - lo) : 23]);
  let d = `M${P[0]}`; for (let i = 1; i < P.length; i++) { const x = (P[i][0] + P[i - 1][0]) / 2; d += `C${x} ${P[i - 1][1]} ${x} ${P[i][1]} ${P[i]}`; }
  return `<svg viewBox="0 0 118 46" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--blue)" stroke-width="3" stroke-linecap="round"/><circle cx="${P.at(-1)[0]}" cy="${P.at(-1)[1]}" r="5.500" fill="var(--sun)" stroke="var(--card)" stroke-width="2.500"/></svg>`;
}
function drawProgress() {
  const wk = []; const first = S.log[0] ? monday(day0(S.log[0].d)) : monday(Date.now());
  for (let i = 0; i < 5; i++) { const m = plus(monday(Date.now()), -7 * i); if (i && iso(m) < iso(first)) break; wk.push(`<div class="l"><span>${i ? m.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) : 'This week'}</span>${[0, 1, 2, 3, 4, 5, 6].map((d) => mark(iso(plus(m, d)))).join('')}</div>`); }
  const lifts = Object.entries(DAYS).filter(([k]) => isGym(k)).flatMap(([, d]) => d.moves).map((m) => {
    const p = S.log.filter((l) => l.moves[m.id]).map((l) => { const e = l.moves[m.id]; return { d: l.d, v: m.load ? e.w : Math.max(...e.r) }; }).filter((x) => x.v != null); return [m, p]; }).filter(([, p]) => p.length);
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>Progress</h2></div></div>
    <div class="sec" style="margin-top:6px"><h3>Days trained</h3><div class="pan wks">${wk.join('')}<div class="key" style="margin-top:2px"><span><i class="m g"></i>Gym</span><span><i class="m h"></i>Home</span></div></div></div>
    <div class="sec"><h3>Goals</h3><p>Tap one when it changes.</p><div class="rows" style="margin:0">${PROGRAM.goals.map((g) => goalHTML(g)).join('')}</div></div>
    <div class="sec"><h3>Lifts</h3><div class="rows" style="margin:0">${lifts.length ? lifts.map(([m, p]) => { const a = p[0].v, z = p.at(-1).v; return `<div class="lift"><div><b>${esc(m.name)}</b><span>${p.length < 2 ? 'First time' : z > a ? `Up ${fmt(z - a)} ${m.load ? 'lb' : unitOf(m)}` : z < a ? `Started at ${fmt(a)}` : 'Holding steady'}</span></div>${line(p)}<div class="v">${fmt(z)}<small>${m.load ? 'lb' : unitOf(m)}</small></div></div>`; }).join('') : '<p class="empty">Each lift shows up here after its first session.</p>'}</div></div></div>`;
}
const goalHTML = (g) => { const n = S.goals[g.id] ?? 0; return `<button class="goal" data-goal="${g.id}" aria-expanded="false"><span class="g1">${esc(g.name)}</span><span class="bars">${g.steps.map((_, i) => `<i class="${i <= n ? 'on' : ''}${i === n ? ' last' : ''}"></i>`).join('')}</span><span class="now"><b>${esc(g.steps[n])}</b>${n < 3 ? `<span>Next: ${esc(g.steps[n + 1].replace(/^./, (c) => /^I /.test(g.steps[n + 1]) ? c : c.toLowerCase()))}</span>` : '<span>Goal reached</span>'}</span></button><div class="pick" id="p-${g.id}"><div inert>${g.steps.map((s, i) => `<button data-pick="${g.id}:${i}" class="${i === n ? 'on' : ''}">${esc(s)}</button>`).join('')}</div></div>`; };

/* ---- settings ---- */
function drawSettings() {
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>Settings</h2></div></div>
    <div class="sec" style="margin-top:6px"><h3>Appearance</h3><div class="sg">${[['', 'Auto'], ['light', 'Light'], ['dark', 'Dark']].map(([v, l]) => `<button data-theme-set="${v}" class="${S.theme === v ? 'on' : ''}">${l}</button>`).join('')}</div></div>
    <div class="sec"><h3>Backup</h3><p>Everything is saved on this phone only. Copy a backup now and then and text it to Tanner.</p><div class="rows" style="margin:0"><button class="row" data-copy><b>Copy a backup</b></button><button class="row" data-paste><b>Restore from a backup</b></button></div><div id="pasted" hidden style="margin-top:12px"><textarea id="bk" rows="4" aria-label="Paste the backup here" placeholder="Paste the backup here" style="width:100%;border:2px solid var(--line);border-radius:16px;background:var(--card);color:inherit;font:16px/1.4 inherit;padding:12px"></textarea><button class="big full" data-restore style="margin-top:8px">Restore</button></div></div>
    <p class="quiet" style="text-align:center">Version ${VERSION}</p></div>`;
}

/* ---- moving between them ---- */
const hist = (h) => { try { history.pushState(null, '', h); } catch (e) {} };
function go(v, push = true) {
  const sh = $('#sheet');
  if (!v) { view = ''; document.body.classList.remove('open'); sh.style.transform = ''; sh.inert = true; sh.setAttribute('aria-hidden', 'true'); $('#home').inert = false; $$('video', sh).forEach((x) => x.pause()); drawHome(); if (push && location.hash) hist('#'); return; }
  if (DAYS[v]) { begin(v); drawDay(v); DAYS[v].moves.forEach((m) => m.clip && setTimeout(() => clipURL(m.clip), 700)); } else if (v === 'progress') drawProgress(); else drawSettings();
  view = v; sh.scrollTop = 0; sh.inert = false; sh.setAttribute('aria-hidden', 'false'); $('#home').inert = true; void sh.offsetWidth; document.body.classList.add('open');
  if (push) hist('#' + (v === 'settings' ? 'more' : v));
}
const route = () => { const h = location.hash.slice(1).replace('more', 'settings'); go(DAYS[h] || h === 'progress' || h === 'settings' ? h : '', false); };
addEventListener('popstate', route);
let tt; const toast = (m) => { const e = $('#toast'); e.textContent = m; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 2600); };

function finish() {
  const a = S.active; if (!anyDone(a)) { toast('Tap a set first'); return; }
  const gym = isGym(a.day); commit(); const n = weekCount(gym), goal = gym ? PROGRAM.gymGoal : PROGRAM.homeGoal;
  const e = document.createElement('div'); e.className = 'fin'; e.setAttribute('role', 'dialog'); e.setAttribute('aria-label', 'Session saved');
  e.innerHTML = `${scene()}${gator('grow')}<div class="words"><h2>Nice work, ${esc(PROGRAM.who)}</h2><p>${n >= goal ? `${gym ? 'Both gym days' : 'Home routine'} done this week. Go Gators.` : `${n} of ${goal} ${gym ? 'gym' : 'home'} days this week`}</p></div><button>Done</button>`;
  document.body.append(e); const b = $('button', e); b.focus({ preventScroll: true });
  b.onclick = () => { go(''); e.animate([{ opacity: 1 }, { opacity: 0 }], { duration: calm() ? 1 : 280, fill: 'forwards' }).onfinish = () => e.remove(); };
}

/* ---- taps ---- */
let armed = 0;
document.addEventListener('click', (ev) => {
  const b = ev.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.go) go(d.go);
  else if ('back' in d) go('');
  else if (d.set) { const [id, i] = d.set.split(':'); tapSet(id, +i); }
  else if (d.show) show(d.show);
  else if (d.ed) { const c = $('#m-' + d.ed), on = !c.classList.contains('ed'); $$('.mv.ed').forEach((x) => x.classList.remove('ed')); c.classList.toggle('ed', on); }
  else if (d.step) { const [id, f, s] = d.step.split(':'), m = find(id), a = S.active.moves[id], k = f === 'w' ? m.step || 5 : m.unit === 'sec' || m.unit === 'steps' ? 5 : 1; $(`#i-${id}-${f}`).value = fmt(change(id, f, (a[f] || 0) + s * k)); }
  else if ('finish' in d) finish();
  else if ('drop' in d) { if (!anyDone(S.active) || Date.now() - armed < 4000) { S.active = null; save(); go(''); } else { armed = Date.now(); b.textContent = 'Tap again to discard'; setTimeout(() => { b.textContent = 'Discard this session'; }, 4000); } }
  else if (d.goal) { const p = $('#p-' + d.goal), on = !p.classList.contains('on'); $$('.pick.on').forEach((x) => { x.classList.remove('on'); x.firstElementChild.inert = true; }); p.classList.toggle('on', on); p.firstElementChild.inert = !on; b.setAttribute('aria-expanded', on); }
  else if (d.pick) { const [id, i] = d.pick.split(':'), g = PROGRAM.goals.find((x) => x.id === id), p = $('#p-' + id), t = document.createElement('div'); S.goals[id] = +i; save(); t.innerHTML = goalHTML(g); const old = p.previousElementSibling; old.innerHTML = t.firstElementChild.innerHTML; $$('button', p).forEach((x, j) => x.classList.toggle('on', j === +i)); setTimeout(() => { p.classList.remove('on'); p.firstElementChild.inert = true; }, 260); }
  else if ('themeSet' in d) { S.theme = d.themeSet; if (S.theme) document.documentElement.dataset.theme = S.theme; else delete document.documentElement.dataset.theme; save(); $$('[data-theme-set]').forEach((x) => x.classList.toggle('on', x === b)); }
  else if ('copy' in d) navigator.clipboard.writeText(JSON.stringify(S)).then(() => toast('Copied. Paste it in a text to Tanner.'), () => toast('Copying was blocked here'));
  else if ('paste' in d) { $('#pasted').hidden = false; $('#bk').focus(); }
  else if ('restore' in d) { try { const n = JSON.parse($('#bk').value); if (!Array.isArray(n.log) || n.log.some((l) => !/^\d{4}-\d\d-\d\d$/.test(l.d) || !DAYS[l.day] || typeof l.moves !== 'object')) throw 0; S = { ...fresh(), ...n }; save(); toast('Restored'); go(''); } catch (e) { toast('That doesn’t look like a backup'); } }
  else if ('sample' in d) { if (S.sample) { S = { ...fresh(), theme: S.theme }; } else sample(); save(); drawHome(); }
});
document.addEventListener('input', (e) => { const k = e.target.dataset.in; if (!k) return; const [id, f] = k.split(':'), v = parseFloat(e.target.value.replace(',', '.')); if (Number.isFinite(v)) change(id, f, v); });
document.addEventListener('focusin', (e) => { if (e.target.dataset && e.target.dataset.in) e.target.select(); });
document.addEventListener('focusout', (e) => { const k = e.target.dataset && e.target.dataset.in; if (k && S.active) { const [id, f] = k.split(':'); if (S.active.moves[id]) e.target.value = fmt(S.active.moves[id][f]); } });

// From the top of the sheet, pull it down to close.
{ const sh = $('#sheet'); let y0 = null, dy = 0, t0 = 0, x0 = 0;
  sh.addEventListener('touchstart', (e) => { y0 = sh.scrollTop <= 0 && e.touches.length === 1 && !e.target.closest('input,textarea') ? e.touches[0].clientY : null; x0 = e.touches[0].clientX; dy = 0; t0 = Date.now(); }, { passive: true });
  sh.addEventListener('touchmove', (e) => { if (y0 == null) return; const y = e.touches[0].clientY - y0; if (!dy && (y < 6 || Math.abs(e.touches[0].clientX - x0) > y)) { if (y < -4) y0 = null; return; } e.preventDefault(); dy = Math.max(1, y); sh.classList.add('drag'); sh.style.transform = `translateY(${dy}px)`; }, { passive: false });
  const end = () => { if (!dy) return; sh.classList.remove('drag'); const v = dy / Math.max(1, Date.now() - t0); void sh.offsetWidth; sh.style.transform = ''; if (dy > 120 || (v > .6 && dy > 40)) go(''); y0 = null; dy = 0; };
  sh.addEventListener('touchend', end); sh.addEventListener('touchcancel', end); }

/* ---- opening: the sun sets, the gator draws himself, then the whole evening
   folds down into the card on home. Once per launch, tap to skip. ---- */
function splash() {
  const H = $('.hero'); if (!H || calm()) return;
  const el = document.createElement('div'); el.className = 'splash'; el.setAttribute('aria-hidden', 'true');
  el.innerHTML = `<div class="scene bg"></div><div class="scene" style="background:none">${SUN}</div>${gator('grow')}<div class="words"><h1>${hello()}, ${esc(PROGRAM.who)}</h1><p>${esc(longDate())}</p></div>`;
  document.body.append(el); document.body.classList.add('hold'); let done = false, tm;
  const settle = () => {
    if (done) return; done = true; clearTimeout(tm);
    const sun = $('.sunb', el), p = $('.gator', el); sun.style.animation = 'none'; $('.sky', el).classList.add('free'); p.classList.remove('grow');
    const c = H.getBoundingClientRect(), W = innerWidth, V = innerHeight, o = { duration: 640, easing: EASE, fill: 'forwards' };
    const fly = (n, to) => { n.style.transformOrigin = '0 0'; const a = n.getBoundingClientRect(), b = to.getBoundingClientRect(); n.animate([{ transform: 'none' }, { transform: `translate(${b.left - a.left}px,${b.top - a.top}px) scale(${b.width / a.width})` }], o); };
    fly(p, $('.gator', H)); fly(sun, $('.sunb', H));
    $('.bg', el).style.transformOrigin = '0 0'; $('.bg', el).animate([{ transform: 'none' }, { transform: `translate(${c.left}px,${c.top}px) scale(${c.width / W},${c.height / V})` }], o);
    $('.words', el).animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(-14px)' }], { duration: 200, fill: 'forwards' }); $('.glint', el).animate([{ opacity: 1 }, { opacity: 0 }], { duration: 200, fill: 'forwards' });
    document.body.classList.remove('hold'); document.body.classList.add('settle', 'under');
    el.animate([{ clipPath: 'inset(0px 0px 0px 0px round 0px)' }, { clipPath: `inset(${c.top}px ${W - c.right}px ${V - c.bottom}px ${c.left}px round 28px)` }], o); el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, delay: 440, fill: 'forwards' }).onfinish = () => { el.remove(); document.body.classList.remove('settle', 'under'); };
  };
  el.addEventListener('click', settle); tm = setTimeout(settle, 1750);
}

function sample() {
  S = { ...fresh(), theme: S.theme, sample: true, goals: { walk: 1, reach: 1, balance: 1, squat: 0 } };
  const m0 = plus(monday(Date.now()), -28), put = (n, day, k) => { const d = iso(plus(m0, n)); if (d > today()) return; const moves = {}; for (const m of DAYS[day].moves) { moves[m.id] = { r: Array(m.sets).fill(m.reps + (m.load ? 0 : m.unit === 'sec' ? Math.min(10, k * 2) : Math.min(3, k >> 1))) }; if (m.load) moves[m.id].w = ({ 'box-squat': [15, 15, 20, 20, 25], 'block-deadlift': [20, 20, 25, 30, 30], carry: [25, 30, 30, 35, 35] })[m.id][Math.min(4, k)]; } S.log.push({ d, day, moves }); };
  for (let w = 0; w < 5; w++) { put(w * 7 + 1, 'a', w); if (w !== 2) put(w * 7 + 4, 'b', w); for (const x of [[0, 2, 5], [0, 1, 3, 5], [2, 3, 6], [0, 2, 4, 5, 6], [0, 1, 3, 6]][w]) put(w * 7 + x, 'home', w); }
  S.log.sort((a, b) => a.d < b.d ? -1 : a.d > b.d ? 1 : 0);
}

drawHome();
if (location.hash.length > 1) route();
let greeted = false; try { greeted = sessionStorage.getItem('dad-hi') === '1'; sessionStorage.setItem('dad-hi', '1'); } catch (e) {}
if (!greeted && !view) splash();
// Back after midnight: the date and the week move on.
let shown = today(); document.addEventListener('visibilitychange', () => { if (!document.hidden && shown !== today()) { shown = today(); if (S.active && Date.now() - S.active.last > 10 * 36e5) { commit(); go(''); } else if (!view) drawHome(); } });
if ('serviceWorker' in navigator && !PREVIEW) addEventListener('load', () => navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).catch(() => {}));
}
