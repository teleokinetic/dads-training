/* Dad's Training. One file, no build step. His logs live under KEY in
   localStorage; the program lives in program.js and can change freely.
   KEY-good is the last good copy, KEY-bad holds anything unreadable, and
   KEY-before is what a restore replaced. */
{
const VERSION = '1.5.0', KEY = 'dad-state-v1';
const PREVIEW = !/github\.io$|^localhost$|tannerholman/.test(location.hostname);
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => '&#' + c.charCodeAt() + ';');
const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const EASE = 'cubic-bezier(.2,.9,.25,1)';

/* ---- state ---- */
const fresh = () => ({ v: 1, log: [], goals: {}, theme: '', text: '', active: null, parked: {} });
const num = (x) => typeof x === 'number' && Number.isFinite(x), obj = (x) => !!x && typeof x === 'object' && !Array.isArray(x);
const read = (k) => { try { return localStorage.getItem(k); } catch (e) { return null; } };
const write = (k, v) => { try { localStorage.setItem(k, v); return true; } catch (e) { return false; } };
// Goes through saved data piece by piece: one bad entry never costs him the rest.
function tidy(o) {
  if (!obj(o) || !Array.isArray(o.log)) return null;
  let lost = 0; const { unreadable, ...rest } = o, log = [], parked = {}, goals = {};
  for (const l of o.log) {
    if (!obj(l) || !/^\d{4}-\d\d-\d\d$/.test(l.d) || typeof l.day !== 'string' || !obj(l.moves)) { lost++; continue; }
    const moves = {}; let bad = 0;
    for (const id in l.moves) { const e = l.moves[id]; if (obj(e) && Array.isArray(e.r) && e.r.length && e.r.every(num) && (e.w == null || num(e.w))) moves[id] = e; else bad++; }
    lost += bad; if (!bad || Object.keys(moves).length) log.push({ ...l, moves });
  }
  const session = (a) => { if (a == null) return null; if (obj(a) && typeof a.day === 'string' && num(a.last) && obj(a.moves) && Object.values(a.moves).every((m) => obj(m) && Array.isArray(m.r))) { if (a.on && !/^\d{4}-\d\d-\d\d$/.test(a.on)) delete a.on; return a; } lost++; return null; };
  const active = session(o.active); for (const k in obj(o.parked) ? o.parked : {}) { const a = session(o.parked[k]); if (a) parked[a.day] = a; }
  for (const k in obj(o.goals) ? o.goals : {}) if (Number.isInteger(o.goals[k]) && o.goals[k] >= 0) goals[k] = o.goals[k];
  return { lost, s: { ...fresh(), ...rest, log, goals, active, parked, theme: o.theme === 'light' || o.theme === 'dark' ? o.theme : '', text: o.text === 'phone' ? 'phone' : '' } };
}
const parse = (t) => { try { return tidy(JSON.parse(t)); } catch (e) { return null; } };
const badOnes = () => { try { const b = JSON.parse(read(KEY + '-bad')); return Array.isArray(b) ? b : []; } catch (e) { return []; } };
let note = '';
function load() {
  const raw = read(KEY), now = parse(raw), good = parse(read(KEY + '-good'));
  if (now && !now.lost) return now.s;
  if (!raw && !good) return fresh();
  if (raw) write(KEY + '-bad', JSON.stringify([...badOnes(), { at: new Date().toISOString(), raw }].slice(-3)));
  const best = now && !(good && good.s.log.length > now.s.log.length) ? now : good;
  note = best ? 'Your history had a problem. The last good copy is back.' : 'Your history couldn’t be read. A copy is kept. Text Tanner.';
  const s = best ? best.s : fresh(); write(KEY, JSON.stringify(s)); return s;
}
let S = load(), stored = true; delete S.names;
const save = () => { const ok = write(KEY, JSON.stringify(S)); if (!ok && stored) unsaved(); stored = ok; return ok; };
const unsaved = () => toast('This browser isn’t saving. Copy a backup in Settings.', 5000);
const keepGood = () => { if (S.log.length || Object.keys(S.goals).length) write(KEY + '-good', JSON.stringify(S)); };
const pad = (n) => String(n).padStart(2, '0');
const iso = (d) => { d = new Date(d); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
const day0 = (s) => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d, 12); };
const plus = (d, n) => { d = new Date(d); d.setDate(d.getDate() + n); return d; };
const monday = (d) => plus(d, -((new Date(d).getDay() + 6) % 7));
const today = () => iso(Date.now());
const dayName = (d) => d === today() ? 'Today' : d === iso(plus(Date.now(), -1)) ? 'Yesterday' : day0(d).toLocaleDateString(undefined, { weekday: 'long' });
// The last week as buttons, newest first.
const dayPick = (from, on) => `<div class="dp">${[0, 1, 2, 3, 4, 5, 6].slice(from).map((n) => iso(plus(Date.now(), -n))).map((d) => `<button data-day="${d}" class="${d === on ? 'on' : ''}" aria-pressed="${d === on}"><b>${dayName(d)}</b><small>${day0(d).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}</small></button>`).join('')}</div>`;
// Three kinds of day: the home routine, cardio, and everything else is gym.
const DAYS = PROGRAM.days, kind = (k) => k === 'home' || k === 'cardio' ? k : 'gym', isGym = (k) => kind(k) === 'gym';
const unitOf = (m) => m.unit || 'reps';
const target = (m) => `${m.sets} × ${m.reps}${m.unit ? ' ' + m.unit : ''}${m.side ? ', each side' : ''}`;
const lastOf = (id) => { for (let i = S.log.length - 1; i >= 0; i--) { const e = S.log[i].moves[id]; if (e) return e; } return null; };
const logged = (date, what) => S.log.some((l) => l.d === date && kind(l.day) === what);
const inWeek = (what, ref = Date.now()) => { const a = iso(monday(ref)), b = iso(plus(monday(ref), 6)); return S.log.filter((l) => kind(l.day) === what && l.d >= a && l.d <= b); };
const weekCount = (what, ref) => new Set(inWeek(what, ref).map((l) => l.d)).size;
const minutes = (ls) => ls.reduce((n, l) => n + Object.values(l.moves).reduce((k, m) => k + m.r.reduce((a, b) => a + (b || 0), 0), 0), 0);
// Gym days with a weekday: the next one on the calendar, today included, that
// isn't already done this week. Without weekdays they take turns.
const nextGym = () => { const ks = Object.keys(DAYS).filter(isGym);
  if (ks.every((k) => DAYS[k].weekday != null)) { const done = inWeek('gym').map((l) => l.day), end = iso(plus(monday(Date.now()), 6));
    for (let i = 0; i < 14; i++) { const d = plus(Date.now(), i), k = ks.find((x) => DAYS[x].weekday === d.getDay() && !(iso(d) <= end && done.includes(x))); if (k) return k; } }
  const l = [...S.log].reverse().find((x) => isGym(x.day)); return l ? ks[(ks.indexOf(l.day) + 1) % ks.length] : ks[0]; };
const anyDone = (a) => a && Object.values(a.moves).some((m) => m.r.some((x) => x != null));

// One session can be open per day of the program. The one on screen is
// S.active; the others wait in S.parked until he finishes them.
const sessions = () => [S.active, ...Object.values(S.parked)].filter(Boolean);
// on: a day he picked himself, for something he forgot to log. d: the day of his first tap.
const dayOf = (a) => a.on || a.d || iso(a.last);
let missed = '';
function begin(day) {
  if (S.active && S.active.day !== day) { S.parked[S.active.day] = S.active; S.active = null; }
  const a = S.active ||= S.parked[day] || { day, last: Date.now(), moves: {} }; delete S.parked[day];
  if (!anyDone(a)) { delete a.on; if (missed) a.on = missed; } else if (!a.on) a.d = dayOf(a);
  missed = '';
  // The program may have changed since he opened this one: fill in what's new.
  for (const m of DAYS[day].moves) {
    const x = a.moves[m.id], p = lastOf(m.id);
    if (!x) { a.moves[m.id] = { w: m.load ? (p ? p.w : null) : undefined, n: p ? p.r[0] : m.reps, r: Array(m.sets).fill(null) }; continue; }
    while (x.r.length < m.sets) x.r.push(null);
    while (x.r.length > m.sets && x.r.at(-1) == null) x.r.pop();
    if (!num(x.n)) x.n = m.reps;
  }
  save();
}
// Files a session in the log, under the day he started it.
function commit(a) {
  if (anyDone(a)) {
    const moves = {};
    for (const id in a.moves) { const r = a.moves[id].r.filter((x) => x != null); if (r.length) { moves[id] = { r }; if (a.moves[id].w != null) moves[id].w = a.moves[id].w; } }
    S.log.push({ d: dayOf(a), day: a.day, moves }); S.log.sort((x, y) => x.d < y.d ? -1 : x.d > y.d ? 1 : 0);
  }
  if (S.active === a) S.active = null; else delete S.parked[a.day];
  const ok = save(); keepGood(); return ok;
}
// Left open and forgotten: it files itself. Ten hours idle, or three if it's
// already the next day, so last night's never swallows this morning's.
const stale = (a) => { const h = Math.abs(Date.now() - a.last) / 36e5; return h > 10 || (h > 3 && dayOf(a) !== today()); };
const sweep = () => sessions().filter((a) => stale(a) || !DAYS[a.day]).sort((x, y) => x.last - y.last).map((a) => { commit(a); return a.day; });
sweep(); keepGood();

/* ---- drawings ---- */
const I = { down: 'M6 9l6 6 6-6', right: 'M9 5l7 7-7 7', check: 'M5 12.5l4.5 4.5L19 7.5', minus: 'M5 12h14', plus: 'M12 5v14M5 12h14',
  gear: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 4.500v5M9 14.500v5', cal: 'M5 7h14v12H5zM5 11h14M9 4.500V8M15 4.500V8', home: 'M4 11.500L12 5l8 6.500M6.500 10v9h11v-9', chart: 'M5 19V11M12 19V5M19 19v-6', cardio: 'M3 12h4l3-7 4.500 14 3-7H21', gym: 'M8 12h8M8 7v10M16 7v10M4.500 9.500v5M19.500 9.500v5' };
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
const mark = (d) => `<i class="m${logged(d, 'gym') ? ' g' : ''}${logged(d, 'home') ? ' h' : ''}${logged(d, 'cardio') ? ' c' : ''}"></i>`;
const hasCardio = () => !!DAYS.cardio || S.log.some((l) => l.day === 'cardio');
// The three marks, each with its name and, on home, this week's number.
const legend = (say) => `<span class="key">${[['g', 'Gym', say && `${weekCount('gym')} of ${PROGRAM.gymGoal}`], ['h', 'Home', say && `${weekCount('home')} of ${PROGRAM.homeGoal}`], ...(hasCardio() ? [['c', 'Cardio', say && `${fmt(minutes(inWeek('cardio')))} min`]] : [])].map(([c, n, v]) => `<span><i class="m ${c}"></i><span>${n}${v ? `<b>${v}</b>` : ''}</span></span>`).join('')}</span>`;
function drawHome() {
  const open = sessions().filter(anyDone).sort((x, y) => y.last - x.last).map((a) => a.day), k = open.find(isGym) || nextGym(), mon = monday(Date.now());
  const label = open.includes(k) ? 'In progress' : logged(today(), 'gym') ? 'Done today. Next time' : 'Up next';
  // Everything he can do sits together under the hero: home, cardio, then the other gym day.
  const row = (x) => { const w = kind(x), done = w !== 'gym' && logged(today(), w), min = done && w === 'cardio' ? `, ${fmt(minutes(S.log.filter((l) => l.d === today() && l.day === x)))} min` : '';
    return `<button class="row" data-go="${x}"><span class="dot${done ? ' on' : ''}">${ic(done ? 'check' : w)}</span><span><b>${esc(DAYS[x].name)}</b><span class="d">${open.includes(x) ? 'In progress' : done ? `Done today${min}` : esc(DAYS[x].sub)}</span></span><span class="e">${ic('right')}</span></button>`; };
  const rest = Object.keys(DAYS).filter((x) => x !== k), order = [...rest.filter((x) => !isGym(x)), ...rest.filter(isGym)];
  $('#home').innerHTML = `<div class="wrap">
    <div class="top"><div><small>${esc(longDate())}</small><h1>${hello()}, ${esc(PROGRAM.who)}</h1></div><button class="round" data-go="settings" aria-label="Settings">${ic('gear')}</button></div>
    <button class="hero" data-go="${k}">${scene()}${gator()}<div class="tx"><small>${label}</small><h2>${esc(DAYS[k].name)}</h2><small>${esc(DAYS[k].sub)}</small></div><span class="go">${open.includes(k) ? 'Continue' : 'Start'}</span></button>
    <div class="rows">${order.map(row).join('')}</div>
    <button class="wk" data-go="progress"><span class="hd"><b>This week</b><span>Progress${ic('right')}</span></span><span class="days">${[...'MTWTFSS'].map((c, i) => { const d = iso(plus(mon, i)); return `<span class="${d === today() ? 't' : ''}">${c}${mark(d)}</span>`; }).join('')}</span>${legend(true)}</button>
    <button class="quiet miss" data-go="missed">Forgot to log something?</button>
    ${PREVIEW ? `<button class="quiet" data-sample>${S.sample ? 'Preview: clear the sample weeks' : 'Preview: fill in sample weeks'}</button>` : ''}
  </div>`;
}

/* ---- something he forgot ---- */
let missDay = '';
function drawMissed() {
  if (!missDay || missDay >= today() || missDay < iso(plus(Date.now(), -6))) missDay = iso(plus(Date.now(), -1));
  const ks = Object.keys(DAYS), order = [...ks.filter((x) => !isGym(x)), ...ks.filter(isGym)];
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>Add a missed day</h2></div></div>
    <div class="sec" style="margin-top:6px"><h3>Which day?</h3>${dayPick(1, missDay)}</div>
    <div class="sec"><h3>What did you do?</h3><div class="rows" style="margin:0">${order.map((x) => `<button class="row" data-miss="${x}"><span class="dot">${ic(kind(x))}</span><span><b>${esc(DAYS[x].name)}</b>${isGym(x) ? `<span class="d">${esc(DAYS[x].sub)}</span>` : ''}</span><span class="e">${ic('right')}</span></button>`).join('')}</div></div></div>`;
}

/* ---- a session ---- */
let view = '';
const fmt = (x) => x == null ? '' : +(+x).toFixed(2);
function setsHTML(m) {
  const a = S.active.moves[m.id];
  return a.r.map((x, i) => `<button class="st${x != null ? ' on' : ''}${(x ?? a.n) > 99 ? ' long' : ''}" data-set="${m.id}:${i}" aria-pressed="${x != null}" aria-label="Set ${i + 1}, ${x ?? a.n} ${unitOf(m)}">${ic('check')}<span>${fmt(x ?? a.n)}</span>${a.r.length < 3 ? `<small>${unitOf(m)}</small>` : ''}</button>`).join('')
    + (m.load ? `<button class="val${a.w == null ? ' add' : ''}" data-ed="${m.id}" aria-label="Change weight or ${unitOf(m)}">${a.w == null ? 'Weight' : `${fmt(a.w)}<small>lb</small>`}</button>` : `<button class="val add" style="min-width:58px;width:58px" data-ed="${m.id}" aria-label="Change ${unitOf(m)}"><svg class="ic" viewBox="0 0 24 24"><path d="${I.gear}"/></svg></button>`);
}
const stepper = (m, f, label, v) => `<div class="stp"><label for="i-${m.id}-${f}">${label}</label><button data-step="${m.id}:${f}:-1" aria-label="Less">${ic('minus')}</button><input id="i-${m.id}-${f}" data-in="${m.id}:${f}" type="text" inputmode="decimal" autocomplete="off" value="${v ?? ''}" placeholder="0"><button data-step="${m.id}:${f}:1" aria-label="More">${ic('plus')}</button></div>`;
// A cardio machine: less, one wide button that logs the minutes, more.
const cardioHTML = (m) => { const a = S.active.moves[m.id], x = a.r[0], v = x ?? a.n, b = (n) => `<button class="pm" data-step="${m.id}:n:${n}" aria-label="${n < 0 ? 'Less' : 'More'} time, ${esc(m.name)}">${ic(n < 0 ? 'minus' : 'plus')}</button>`;
  return `${b(-1)}<button class="st log${x != null ? ' on' : ''}" data-set="${m.id}:0" aria-pressed="${x != null}" aria-label="Log ${v} min">${ic('check')}<em>Log</em><span>${fmt(v)}</span><small>min</small></button>${b(1)}`; };
const was = (m) => { const e = lastOf(m.id); return e ? `Last time ${fmt(e.r[0])} min` : ''; };
// Which day this session counts for. Tap it to move the whole session.
const whenHTML = () => { const d = anyDone(S.active) || S.active.on ? dayOf(S.active) : today(); return `<div class="when"><button class="wb${d === today() ? '' : ' past'}" data-when aria-expanded="false">${ic('cal')}<span>${dayName(d)}</span>${ic('down')}</button><div class="wp"><div inert>${dayPick(0, d)}</div></div></div>`; };
function setDay(d) { const a = S.active; if (d === today()) { delete a.on; if (anyDone(a)) a.d = d; } else a.on = d; a.last = Date.now(); save(); $('.when').outerHTML = whenHTML(); }
function drawDay(day) {
  const D = DAYS[day], a = S.active, cardio = day === 'cardio';
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>${esc(D.name)}</h2><span class="cnt"></span></div>${cardio ? '' : `<div class="trail">${D.moves.map(() => '<i></i>').join('')}</div>`}</div>
    ${whenHTML()}
    ${D.moves.map((m) => `${m.part ? `<h3 class="part">${esc(m.part)}</h3>` : ''}<article class="mv" id="m-${m.id}"><button class="hd" data-show="${m.id}" aria-expanded="false"><span class="th${m.clip ? '' : ' no'}">${m.clip ? `<img src="clips/${m.clip}.webp" alt="" width="72" height="72"><i><svg viewBox="0 0 10 12"><path d="M1 1v10l8-5z"/></svg></i>` : ''}</span><span><h3>${esc(m.name)}</h3>${cardio ? was(m) && `<p>${was(m)}</p>` : `<p>${target(m)}</p>`}</span><span class="x">${m.clip || m.cue ? ic('down') : ''}</span></button>
      <div class="demo"><div>${m.clip ? `<div class="vid"><img src="clips/${m.clip}.jpg" alt="${esc(m.name)}, shown by a moving figure" loading="lazy"></div>` : ''}${m.cue ? `<p class="cue">${esc(m.cue)}</p>` : ''}</div></div>
      <div class="sets">${cardio ? cardioHTML(m) : setsHTML(m)}</div>
      ${cardio ? '' : `<div class="edit"><div inert>${m.load ? stepper(m, 'w', 'Weight, lb', fmt(a.moves[m.id].w)) : ''}${stepper(m, 'n', unitOf(m) === 'sec' ? 'Seconds' : unitOf(m) === 'steps' ? 'Steps' : 'Reps', fmt(a.moves[m.id].n))}</div></div>`}</article>`).join('')}
    <button class="big" data-finish>Finish</button><button class="quiet" data-drop>Discard this session</button></div>`;
  tally();
}
function tally() {
  if (!S.active) return; const ms = DAYS[S.active.day].moves; let c = 0;
  ms.forEach((m, i) => { const ok = S.active.moves[m.id].r.every((x) => x != null); c += ok; $$('.trail i')[i]?.classList.toggle('on', ok); $('#m-' + m.id)?.classList.toggle('done', ok); });
  // Cardio isn't a list to get through: he sees his minutes, and one machine is enough.
  const cardio = S.active.day === 'cardio', e = $('.cnt'); if (e) e.textContent = cardio ? (c ? `${fmt(minutes([S.active]))} min` : '') : `${c} of ${ms.length}`;
  $('[data-finish]')?.classList.toggle('full', cardio ? c > 0 : c === ms.length);
}
const find = (id) => DAYS[S.active.day].moves.find((m) => m.id === id);
// Only touches the numbers, so the button he pressed stays the same element.
function refresh(id) {
  const m = find(id), a = S.active.moves[id], c = $('#m-' + id); if (!c) return;
  $$('.st', c).forEach((b, i) => { const x = a.r[i], on = x != null; b.classList.toggle('on', on); b.classList.toggle('long', (x ?? a.n) > 99); b.setAttribute('aria-pressed', on); $('span', b).textContent = fmt(x ?? a.n); b.setAttribute('aria-label', m.unit === 'min' ? `Log ${x ?? a.n} min` : `Set ${i + 1}, ${x ?? a.n} ${unitOf(m)}`); });
  const v = $('.val', c); if (m.load) { v.classList.toggle('add', a.w == null); v.innerHTML = a.w == null ? 'Weight' : `${fmt(a.w)}<small>lb</small>`; }
  tally();
}
// A second tap within a third of a second is a bounce, not a change of mind.
let tapped = '', tappedAt = 0;
function tapSet(id, i) { const now = Date.now(), k = id + i; if (tapped === k && now - tappedAt < 350) return; tapped = k; tappedAt = now;
  const a = S.active.moves[id]; if (!anyDone(S.active)) S.active.d = today(); a.r[i] = a.r[i] == null ? a.n : null; S.active.last = now; save(); refresh(id); edit(); if (navigator.vibrate) navigator.vibrate(8); }
// A change after a set is ticked corrects that last set and carries forward.
function change(id, f, v) {
  const a = S.active.moves[id]; v = Math.min(999, Math.max(0, v)); S.active.last = Date.now(); if (f === 'n') { v = Math.max(1, Math.round(v)); a.n = v; let k = -1; a.r.forEach((x, i) => { if (x != null) k = i; }); if (k >= 0 && k === a.r.length - 1) a.r[k] = v; } else a.w = v || null;
  save(); refresh(id); return f === 'n' ? a.n : a.w;
}

// Opens one weight box and shuts the rest. Shut ones can't be reached by the
// keyboard's arrows, and the keyboard goes away with them.
function edit(c) {
  $$('.mv.ed').forEach((x) => { if (x !== c) { x.classList.remove('ed'); $('.edit>div', x).inert = true; if (x.contains(document.activeElement)) document.activeElement.blur(); } });
  if (c) { c.classList.add('ed'); $('.edit>div', c).inert = false; }
}

/* ---- the moving figure: it grows out of its picture ---- */
const blobs = {}, ready = {};   // ready: loaded, so it can start inside the tap itself
const clipURL = (n) => blobs[n] ||= fetch(`clips/${n}.mp4`).then((r) => { if (!r.ok) throw 0; return r.blob(); }).then((b) => ready[n] = URL.createObjectURL(b.type.startsWith('video') ? b : new Blob([b], { type: 'video/mp4' }))).catch(() => { delete blobs[n]; return `clips/${n}.mp4`; });
// Lets go of the phone's video decoder as well as the element.
const stop = (v) => { v.pause(); v.removeAttribute('src'); v.load(); v.remove(); };
function shut(o) {
  o.classList.remove('show'); $('.hd', o).setAttribute('aria-expanded', 'false'); const vid = $('.vid', o), v = $('video', o);
  if (vid) { vid.getAnimations().forEach((a) => a.cancel()); vid.style.zIndex = ''; vid.parentElement.style.overflow = ''; }
  if (v) { v.pause(); setTimeout(() => stop(v), 480); }
}
function show(id) {
  const c = $('#m-' + id), was = c.classList.contains('show');
  $$('.mv.show').forEach(shut);
  if (was) return;
  const m = find(id), vid = $('.vid', c), th = $('.th', c); c.classList.add('show'); $('.hd', c).setAttribute('aria-expanded', 'true');
  if (!vid) return;
  $$('video', vid).forEach(stop);
  const v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', ''); v.setAttribute('aria-hidden', 'true'); v.style.opacity = 0;
  v.addEventListener('playing', () => { v.style.opacity = 1; }, { once: true });
  const open = () => v.isConnected && c.classList.contains('show');
  const run = () => { const p = v.play(); if (p) p.catch((e) => { if (e.name === 'NotAllowedError') { v.controls = true; v.style.opacity = 1; } }); };
  // Now and then a player says it's playing and never moves: start it over.
  const nudge = (n) => setTimeout(() => { if (open() && !v.paused && v.readyState > 2 && v.currentTime === 0) { v.load(); run(); if (n) nudge(n - 1); } }, 1200);
  const start = (u) => { if (!open()) return; v.src = u; run(); nudge(2); };
  vid.append(v); if (ready[m.clip]) start(ready[m.clip]); else clipURL(m.clip).then(start);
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
// Cardio minutes, one bar a week, this week last.
function cardioWeeks() {
  if (!hasCardio()) return '';
  const w = [4, 3, 2, 1, 0].map((i) => { const m = plus(monday(Date.now()), -7 * i); return { n: minutes(inWeek('cardio', m)), l: i ? m.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) : 'This week' }; }), top = Math.max(...w.map((x) => x.n));
  return `<div class="sec"><h3>Cardio minutes</h3>${top ? `<div class="pan cw">${w.map((x, i) => `<div class="${i === 4 ? 'now' : ''}"><b>${fmt(x.n)}</b><i style="height:${x.n ? Math.max(6, Math.round(84 * x.n / top)) : 3}px"></i><span>${x.l}</span></div>`).join('')}</div>` : '<div class="rows" style="margin:0"><p class="empty">Your minutes for each week show up here.</p></div>'}</div>`;
}
function drawProgress() {
  const wk = []; const first = S.log[0] ? monday(day0(S.log[0].d)) : monday(Date.now());
  for (let i = 0; i < 5; i++) { const m = plus(monday(Date.now()), -7 * i); if (i && iso(m) < iso(first)) break; wk.push(`<div class="l"><span>${i ? m.toLocaleDateString(undefined, { month: 'short', day: 'numeric' }) : 'This week'}</span>${[0, 1, 2, 3, 4, 5, 6].map((d) => mark(iso(plus(m, d)))).join('')}</div>`); }
  const lifts = Object.entries(DAYS).filter(([k]) => isGym(k)).flatMap(([, d]) => d.moves).filter((m, i, all) => all.findIndex((x) => x.id === m.id) === i).map((m) => {
    const es = S.log.filter((l) => l.moves[m.id]), load = m.load && es.some((l) => l.moves[m.id].w != null); // no weight typed yet: chart the reps
    return [{ ...m, load }, es.map((l) => { const e = l.moves[m.id]; return { d: l.d, v: load ? e.w : Math.max(...e.r) }; }).filter((x) => x.v != null)]; }).filter(([, p]) => p.length);
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>Progress</h2></div></div>
    <div class="sec" style="margin-top:6px"><h3>Days trained</h3><div class="pan wks">${wk.join('')}${legend()}</div></div>
    ${cardioWeeks()}
    <div class="sec"><h3>Goals</h3><p>Tap one when it changes.</p><div class="rows" style="margin:0">${PROGRAM.goals.map((g) => goalHTML(g)).join('')}</div></div>
    <div class="sec"><h3>Lifts</h3><div class="rows" style="margin:0">${lifts.length ? lifts.map(([m, p]) => { const a = p[0].v, z = p.at(-1).v; return `<div class="lift"><div><b>${esc(m.name)}</b><span>${p.length < 2 ? 'First time' : z > a ? `Up ${fmt(z - a)} ${m.load ? 'lb' : unitOf(m)}` : z < a ? `Started at ${fmt(a)}` : 'Holding steady'}</span></div>${line(p)}<div class="v">${fmt(z)}<small>${m.load ? 'lb' : unitOf(m)}</small></div></div>`; }).join('') : '<p class="empty">Each lift shows up here after its first session.</p>'}</div></div></div>`;
}
const goalHTML = (g) => { const top = g.steps.length - 1, n = Math.min(S.goals[g.id] ?? 0, top); return `<button class="goal" data-goal="${g.id}" aria-expanded="false"><span class="g1">${esc(g.name)}</span><span class="bars">${g.steps.map((_, i) => `<i class="${i <= n ? 'on' : ''}${i === n ? ' last' : ''}"></i>`).join('')}</span><span class="now"><b>${esc(g.steps[n])}</b>${n < top ? `<span>Next: ${esc(g.steps[n + 1].replace(/^./, (c) => /^I /.test(g.steps[n + 1]) ? c : c.toLowerCase()))}</span>` : '<span>Goal reached</span>'}</span></button><div class="pick" id="p-${g.id}"><div inert>${g.steps.map((s, i) => `<button data-pick="${g.id}:${i}" class="${i === n ? 'on' : ''}">${esc(s)}</button>`).join('')}</div></div>`; };

/* ---- automatic backup ----
   After Finish, and at the next open if there was no signal, his log goes to
   the Gym Sync script in Tanner's Google account (strength-rebuild/drive-sync),
   which keeps it in Drive and a private repo. The address and key come from a
   code pasted once in Settings; they live only on his phone, never in here. */
const BK = KEY + '-backup';
let bk = (() => { try { const b = JSON.parse(read(BK)); return obj(b) && /^https:\/\//.test(b.u) && b.k ? b : null; } catch (e) { return null; } })(), sending = null, again = false;
const keepBk = () => write(BK, JSON.stringify(bk));
const outgoing = () => { const { active, parked, sample, names, ...rest } = S, n = {}; for (const k in DAYS) { n[k] = { name: DAYS[k].name }; for (const m of DAYS[k].moves) n[m.id] = { name: m.name, unit: unitOf(m) }; } return { ...rest, names: { ...(obj(names) ? names : {}), ...n } }; };
const stamp = () => { const t = JSON.stringify([S.log, S.goals]); let h = 0; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619); return (h >>> 0).toString(36) + '.' + t.length; };
const waiting = () => !!bk && bk.sent !== stamp();
// Two copies of his log become one: everything in either, nothing twice.
function merge(a, b) { const left = b.map((x) => JSON.stringify(x)); for (const x of a) { const i = left.indexOf(JSON.stringify(x)); if (i >= 0) left.splice(i, 1); } return [...a, ...left.map((x) => JSON.parse(x))].sort((x, y) => x.d < y.d ? -1 : x.d > y.d ? 1 : 0); }
async function pull() {
  const r = await (await fetch(`${bk.u}?app=dad&key=${encodeURIComponent(bk.k)}&t=${Date.now()}`, { cache: 'no-store' })).json();
  if (!r.ok) { if (r.error === 'empty') return 0; throw r.error || 'failed'; }
  const got = tidy(r.state); if (!got) throw 'unreadable';
  const log = merge(S.log, got.s.log), n = log.length - S.log.length; S.log = log; S.goals = { ...got.s.goals, ...S.goals }; if (n) { save(); keepGood(); } return n;
}
function push(force) {
  if (!bk || PREVIEW || (!force && !waiting())) return Promise.resolve(!!bk);
  if (sending) { again = true; return sending; }
  return sending = (async () => {
    let n = 0;
    try {
      for (let i = 0; i < 2; i++) {
        if (!bk.sent) n += await pull();   // first time: never write over what's already there
        const is = stamp(), body = JSON.stringify({ app: 'dad', key: bk.k, version: VERSION, state: outgoing() });
        const r = await (await fetch(bk.u, { method: 'POST', body, cache: 'no-store', keepalive: body.length < 6e4, headers: { 'Content-Type': 'text/plain;charset=utf-8' } })).json();
        if (r.ok) { bk = { ...bk, sent: is, ok: Date.now(), err: '' }; break; }
        if (r.error !== 'behind' || i) throw r.error || 'failed';
        n += await pull();   // the backup knows sessions this phone doesn't: take them in, then send
      }
    } catch (e) { bk.err = typeof e === 'string' ? e : 'offline'; }
    sending = null; keepBk(); if (view === 'settings') drawBackup(); if (n && !view && idle()) drawHome();
    if (again) { again = false; if (!bk.err) push(); }
    return !bk.err;
  })();
}
async function connect(code) {
  let c = null; try { c = JSON.parse(atob(code.replace(/\s+/g, '').replace(/^GS1\./, ''))); } catch (e) {}
  if (!obj(c) || !/^https:\/\//.test(c.u) || !c.k || c.a !== 'dad') return toast('That isn’t the code for this app');
  const old = bk; bk = { u: c.u, k: c.k }; toast('Connecting…', 9000);
  try { const n = await pull(); if (!await push(true)) throw bk.err; toast(n ? `Backup is on. ${n} ${n === 1 ? 'session' : 'sessions'} brought back.` : 'Backup is on', 4000); }
  catch (e) { const bad = e === 'bad-key'; if (bad) { bk = old; if (old) keepBk(); } else { bk.err = 'offline'; keepBk(); } toast(bad ? 'That code no longer works. Ask Tanner for a new one.' : 'No connection yet. It will try again by itself.', 5000); }
  if (view === 'settings') drawBackup();
}
const ago = (t) => { const d = iso(t); return `${d === today() ? 'today' : d === iso(plus(Date.now(), -1)) ? 'yesterday' : new Date(t).toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}, ${new Date(t).toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' })}`; };
const manual = () => `<div class="rows" style="margin:0"><button class="row" data-copy><b>Copy a backup</b></button><button class="row" data-paste><b>Restore from a backup</b></button></div><div id="pasted" hidden style="margin-top:12px"><textarea id="bk" rows="4" aria-label="Paste the backup here" placeholder="Paste the backup here"></textarea><button class="big full" data-restore style="margin-top:8px">Restore</button></div>`;
const codeBox = () => `<div class="cbox"><input id="code" type="text" aria-label="Backup code" placeholder="Paste the code from Tanner" autocomplete="off" autocapitalize="off" spellcheck="false"><button data-connect>Turn on</button></div>`;
function drawBackup() {
  const e = $('#backup'); if (!e) return; const bad = bk && bk.err === 'bad-key';
  e.innerHTML = bk && !bad ? `<div class="rows" style="margin:0"><div class="row"><span class="dot${bk.ok && !waiting() ? ' on' : ''}">${ic(bk.ok && !waiting() ? 'check' : 'cal')}</span><span><b>${bk.ok && !waiting() ? 'Backed up' : 'Waiting for a connection'}</b><span class="d">${bk.ok ? `Last saved ${ago(bk.ok)}` : 'It sends by itself'}</span></span></div></div>`
    : `<p>${bad ? 'The backup code stopped working. Ask Tanner for a new one.' : 'Everything is saved on this phone only. Turn on the backup and it saves itself after every session.'}</p>${codeBox()}<details><summary>Back up by hand</summary>${manual()}</details>`;
}

/* ---- settings ---- */
function drawSettings() {
  $('#sheet').innerHTML = `<div class="wrap"><div class="bar"><div class="r"><button class="round" data-back aria-label="Close">${ic('down')}</button><h2>Settings</h2></div></div>
    <div class="sec" style="margin-top:6px"><h3>Appearance</h3><div class="sg">${[['', 'Auto'], ['light', 'Light'], ['dark', 'Dark']].map(([v, l]) => `<button data-theme-set="${v}" class="${S.theme === v ? 'on' : ''}">${l}</button>`).join('')}</div></div>
    <div class="sec"><h3>Text size</h3><p>Match iPhone uses the size set in your iPhone’s Settings, under Display &amp; Brightness, Text Size.</p><div class="sg two">${[['', 'Standard'], ['phone', 'Match iPhone']].map(([v, l]) => `<button data-text-set="${v}" class="${S.text === v ? 'on' : ''}">${l}</button>`).join('')}</div></div>
    <div class="sec"><h3>Backup</h3><div id="backup"></div></div>
    <p class="quiet" style="text-align:center">Version ${VERSION}</p></div>`;
  drawBackup();
}

/* ---- moving between them ---- */
// One step of browser history while a sheet is open, none on home, so a swipe
// back closes the sheet and never reopens an old one.
let leaving = 0, next = '';
const put = (v, how) => { try { history[how]({ sheet: 1 }, '', '#' + (v === 'settings' ? 'more' : v)); } catch (e) {} };
const enter = (v) => { if (Date.now() - leaving < 1000) next = v; else put(v, history.state ? 'replaceState' : 'pushState'); };
const leave = () => { next = ''; if (Date.now() - leaving < 1000) return; try { if (history.state) { leaving = Date.now(); history.back(); } else if (location.hash) history.replaceState(null, '', location.pathname + location.search); } catch (e) {} };
function go(v, push = true) {
  const sh = $('#sheet'); armed = 0; if (sh.contains(document.activeElement)) document.activeElement.blur();
  if (!v) { view = ''; document.body.classList.remove('open'); sh.style.transform = ''; sh.inert = true; sh.setAttribute('aria-hidden', 'true'); $('#home').inert = false; $$('video', sh).forEach((x) => { x.pause(); setTimeout(() => stop(x), 600); }); drawHome(); if (push) leave(); return; }
  $$('video', sh).forEach(stop);
  if (DAYS[v]) { begin(v); drawDay(v); DAYS[v].moves.forEach((m) => m.clip && setTimeout(() => clipURL(m.clip), 700)); } else if (v === 'progress') drawProgress(); else if (v === 'missed') drawMissed(); else drawSettings();
  view = v; sh.scrollTop = 0; sh.inert = false; sh.setAttribute('aria-hidden', 'false'); $('#home').inert = true; void sh.offsetWidth; document.body.classList.add('open');
  if (push) enter(v);
}
const route = () => { const h = location.hash.slice(1).replace('more', 'settings'); go(DAYS[h] || h === 'progress' || h === 'settings' || h === 'missed' ? h : '', false); };
addEventListener('popstate', () => { if (Date.now() - leaving < 1000) { leaving = 0; if (next) put(next, 'pushState'); next = ''; } else route(); });
function toast(m, ms = 2600) { const e = $('#toast'); e.textContent = m; e.style.width = ms > 2600 ? 'max-content' : ''; e.classList.add('on'); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove('on'), ms); }
function paint() {
  const r = document.documentElement; if (S.theme) r.dataset.theme = S.theme; else delete r.dataset.theme;
  // Text size: as designed, or the iPhone's own (17 is its normal size), up to half as big again.
  let t = 1; if (S.text === 'phone') { const e = document.createElement('i'); e.className = 'sys'; document.body.append(e); t = Math.min(1.5, Math.max(1, parseFloat(getComputedStyle(e).fontSize) / 17 || 1)); e.remove(); }
  r.style.setProperty('--t', t); r.style.setProperty('--h', 1 + (t - 1) * .5); r.classList.toggle('larger', t > 1.15);
}

function finish() {
  if ($('.fin')) return; const a = S.active; if (!anyDone(a)) { toast(a && a.day === 'cardio' ? 'Tap Log first' : 'Tap a set first'); return; }
  const w = kind(a.day), ref = day0(dayOf(a)), mins = minutes([{ moves: Object.fromEntries(Object.entries(a.moves).map(([k, m]) => [k, { r: m.r }])) }]), ok = commit(a), n = weekCount(w, ref), gym = w === 'gym', goal = gym ? PROGRAM.gymGoal : PROGRAM.homeGoal, wk = minutes(inWeek('cardio', ref)), past = dayOf(a) !== today(), week = iso(ref) >= iso(monday(Date.now())) ? 'this week' : 'that week';
  const said = w === 'cardio' ? `${fmt(mins)} ${mins === 1 ? 'minute' : 'minutes'} of cardio${wk > mins ? `, ${fmt(wk)} ${week}` : ''}` : n >= goal ? `${gym ? 'Both gym days' : 'Home routine'} done ${week}. Go Gators.` : `${n} of ${goal} ${gym ? 'gym' : 'home'} days ${week}`;
  const e = document.createElement('div'); e.className = 'fin'; e.setAttribute('role', 'dialog'); e.setAttribute('aria-label', 'Session saved');
  e.innerHTML = `${scene()}${gator('grow')}<div class="words"><h2>Nice work, ${esc(PROGRAM.who)}</h2><p>${past ? `Saved for ${dayName(dayOf(a)).replace('Yesterday', 'yesterday')}.<br>` : ''}${said}</p></div><button>Done</button>`;
  document.body.append(e); $('#sheet').inert = true; leave(); if (!ok) unsaved(); push(); const b = $('button', e), t0 = Date.now(); b.focus({ preventScroll: true });
  // The second half of a double tap on Finish lands here: let it pass.
  b.onclick = () => { if (Date.now() - t0 < 600) return; go(''); e.animate([{ opacity: 1 }, { opacity: 0 }], { duration: calm() ? 1 : 280, fill: 'forwards' }).onfinish = () => e.remove(); };
}

/* ---- taps ---- */
let armed = 0;
const nudgeBy = (id, f, by) => { const v = change(id, f, (S.active.moves[id][f] || 0) + by), box = $(`#i-${id}-${f}`); if (box) box.value = fmt(v); };
// Holding + or - on a cardio machine keeps going, so 20 to 45 isn't 25 taps.
{ let t = 0, held = false; const off = () => { clearTimeout(t); t = 0; };
  document.addEventListener('pointerdown', (e) => { const b = e.target.closest?.('.pm'); held = false; off(); if (!b || e.button) return; const [id, f, s] = b.dataset.step.split(':'); let gap = 190;
    const run = () => { if (!S.active?.moves[id] || !b.isConnected) return off(); held = true; nudgeBy(id, f, +s); gap = Math.max(60, gap * .9); t = setTimeout(run, gap); }; t = setTimeout(run, 420); });
  for (const n of ['pointerup', 'pointercancel', 'blur']) addEventListener(n, off, { passive: true });
  document.addEventListener('visibilitychange', off);
  // The click that ends a hold isn't one more tap.
  document.addEventListener('click', (e) => { if (held && e.target.closest('.pm')) { e.stopImmediatePropagation(); held = false; } }, true); }
document.addEventListener('click', (ev) => {
  const b = ev.target.closest('button'); if (!b) return; const d = b.dataset;
  if (d.go) { if (d.go === 'missed') missDay = ''; go(d.go); }
  else if (d.miss) { const a = sessions().find((x) => x.day === d.miss); if (anyDone(a)) toast(`You have ${DAYS[d.miss].name} open. Finish that first.`, 4000); else { missed = missDay; go(d.miss); } }
  else if (d.day) { if (view === 'missed') { missDay = d.day; $$('.dp button').forEach((x) => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); } else setDay(d.day); }
  else if ('when' in d) { const w = b.parentElement, on = w.classList.toggle('open'); b.setAttribute('aria-expanded', on); $('.wp>div', w).inert = !on; }
  else if ('back' in d) go('');
  else if (d.set) { const [id, i] = d.set.split(':'); tapSet(id, +i); }
  else if (d.show) show(d.show);
  else if (d.ed) { const c = $('#m-' + d.ed); edit(c.classList.contains('ed') ? null : c); }
  else if (d.step) { const [id, f, s] = d.step.split(':'), m = find(id), a = S.active.moves[id], k = f === 'w' ? m.step || 5 : m.unit === 'sec' || m.unit === 'steps' ? 5 : 1; nudgeBy(id, f, s * k); }
  else if ('connect' in d) connect($('#code').value);
  else if ('finish' in d) finish();
  else if ('drop' in d) { const gap = Date.now() - armed; if (!anyDone(S.active) || (gap > 500 && gap < 4000)) { S.active = null; save(); go(''); } else if (gap >= 4000) { armed = Date.now(); b.textContent = 'Tap again to discard'; setTimeout(() => { b.textContent = 'Discard this session'; }, 4000); } }
  else if (d.goal) { const p = $('#p-' + d.goal), on = !p.classList.contains('on'); $$('.pick.on').forEach((x) => { x.classList.remove('on'); x.firstElementChild.inert = true; }); p.classList.toggle('on', on); p.firstElementChild.inert = !on; b.setAttribute('aria-expanded', on); }
  else if (d.pick) { const [id, i] = d.pick.split(':'), g = PROGRAM.goals.find((x) => x.id === id), p = $('#p-' + id), t = document.createElement('div'); S.goals[id] = +i; save(); push(); t.innerHTML = goalHTML(g); const old = p.previousElementSibling; old.innerHTML = t.firstElementChild.innerHTML; $$('button', p).forEach((x, j) => x.classList.toggle('on', j === +i)); setTimeout(() => { p.classList.remove('on'); p.firstElementChild.inert = true; }, 260); }
  else if ('themeSet' in d) { S.theme = d.themeSet; paint(); save(); $$('[data-theme-set]').forEach((x) => x.classList.toggle('on', x === b)); }
  else if ('textSet' in d) { S.text = d.textSet; paint(); save(); $$('[data-text-set]').forEach((x) => x.classList.toggle('on', x === b)); }
  else if ('copy' in d) navigator.clipboard.writeText(JSON.stringify(badOnes().length ? { ...S, unreadable: badOnes() } : S)).then(() => toast('Copied. Paste it in a text to Tanner.'), () => toast('Copying was blocked here'));
  else if ('paste' in d) { $('#pasted').hidden = false; $('#bk').focus(); }
  else if ('restore' in d) { try { const t = $('#bk').value.replace(/[“”„]/g, '"').replace(/\u00a0/g, ' '), n = tidy(JSON.parse(t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1))); if (!n || n.lost) throw 0; write(KEY + '-before', JSON.stringify(S)); S = n.s; sweep(); const ok = save(); keepGood(); push(); paint(); go(''); if (ok) toast('Restored'); else unsaved(); } catch (e) { toast('That doesn’t look like a backup'); } }
  else if ('sample' in d) { if (S.sample) { S = { ...fresh(), theme: S.theme }; } else sample(); save(); drawHome(); }
});
document.addEventListener('input', (e) => { const k = e.target.dataset.in; if (!k || !S.active) return; const [id, f] = k.split(':'), v = parseFloat(e.target.value.replace(',', '.')); if (Number.isFinite(v)) change(id, f, v); });
document.addEventListener('focusin', (e) => { if (e.target.dataset && e.target.dataset.in) e.target.select(); });
document.addEventListener('focusout', (e) => { const k = e.target.dataset && e.target.dataset.in; if (k && S.active) { const [id, f] = k.split(':'); if (S.active.moves[id]) e.target.value = fmt(S.active.moves[id][f]); } });

// The iPhone's keyboard slides over the page without resizing it. Make room
// under the sheet and bring the box he's typing in above the keys.
const typing = () => { const e = document.activeElement; return e && e.matches('#sheet input,#sheet textarea') ? e : null; };
function lift() {
  const e = typing(), v = window.visualViewport, sh = $('#sheet'); if (!e || !v || v.scale > 1.05) return;
  const cover = innerHeight - v.height; sh.style.paddingBottom = cover > 80 ? `${cover}px` : ''; if (cover <= 80) return;
  const b = e.getBoundingClientRect(), low = b.bottom - (v.offsetTop + v.height - 16), high = b.top - (v.offsetTop + 130);
  if (low > 0) sh.scrollTop += low; else if (high < 0) sh.scrollTop += high;
}
document.addEventListener('focusin', () => { if (!typing()) return; window.visualViewport?.addEventListener('resize', lift); setTimeout(lift, 400); });
document.addEventListener('focusout', () => setTimeout(() => { if (typing()) return; window.visualViewport?.removeEventListener('resize', lift); $('#sheet').style.paddingBottom = ''; scrollTo(0, 0); }, 120));

// From the top of the sheet, pull it down to close.
{ const sh = $('#sheet'); let y0 = null, dy = 0, t0 = 0, x0 = 0;
  sh.addEventListener('touchstart', (e) => { if (dy) { sh.classList.remove('drag'); sh.style.transform = ''; } y0 = sh.scrollTop <= 0 && e.touches.length === 1 && !e.target.closest('input,textarea') ? e.touches[0].clientY : null; x0 = e.touches[0].clientX; dy = 0; t0 = Date.now(); }, { passive: true });
  sh.addEventListener('touchmove', (e) => { if (y0 == null) return; const y = e.touches[0].clientY - y0; if (!dy && (y < 10 || Math.abs(e.touches[0].clientX - x0) > y)) { if (y < -4) y0 = null; return; } e.preventDefault(); dy = Math.max(1, y); sh.classList.add('drag'); sh.style.transform = `translateY(${dy}px)`; }, { passive: false });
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
  const m0 = plus(monday(Date.now()), -28), put = (n, day, k) => { const d = iso(plus(m0, n)); if (d > today()) return; const moves = {}; for (const m of DAYS[day].moves) { moves[m.id] = { r: Array(m.sets).fill(m.reps + (m.load ? 0 : m.unit === 'sec' ? Math.min(10, k * 2) : Math.min(3, k >> 1))) }; if (m.load) moves[m.id].w = ({ 'box-squat': [15, 15, 20, 20, 25], 'block-deadlift': [20, 20, 25, 30, 30], carry: [25, 30, 30, 35, 35] }[m.id] || [20, 25, 25, 30, 35])[Math.min(4, k)]; } S.log.push({ d, day, moves }); };
  for (let w = 0; w < 5; w++) { put(w * 7 + 1, 'a', w); if (w !== 2) put(w * 7 + 4, 'b', w); for (const x of [[0, 2, 5], [0, 1, 3, 5], [2, 3, 6], [0, 2, 4, 5, 6], [0, 1, 3, 6]][w]) put(w * 7 + x, 'home', w); for (const x of [[2], [0, 3], [2, 5], [0, 3], [0, 2, 5]][w]) { const d = iso(plus(m0, w * 7 + x)); if (d <= today()) S.log.push({ d, day: 'cardio', moves: { [['treadmill', 'bike', 'elliptical'][(w + x) % 3]]: { r: [15 + w * 3] } } }); } }
  S.log.sort((a, b) => a.d < b.d ? -1 : a.d > b.d ? 1 : 0);
}

paint(); drawHome();
if (location.hash.length > 1) route();
let greeted = false; try { greeted = sessionStorage.getItem('dad-hi') === '1'; sessionStorage.setItem('dad-hi', '1'); } catch (e) {}
if (!greeted && !view) splash();
if (note) toast(note, 7000);
push().then((ok) => { if (bk && !ok && waiting() && Date.now() - (bk.ok || 0) > 14 * 864e5 && bk.ok) toast('The backup hasn’t gone through in two weeks. Tell Tanner.', 6000); });
try { navigator.storage.persist().catch(() => {}); } catch (e) {}   // asks the phone not to clear his history when space runs low
let reg = null, renewed = false;
const idle = () => !view && !$('.fin') && !$('.splash');
// He's back in the app: forgotten sessions get filed, the greeting and the week
// move on, an open clip plays again, and a new version loads if he's on home.
document.addEventListener('visibilitychange', () => {
  if (document.hidden) return;
  paint();   // he may have just changed the iPhone's text size
  if (sweep().includes(view)) go(''); else if (!view && !$('.splash')) drawHome();
  push();
  const v = $('.mv.show video'); if (v && view && v.paused && !v.controls) v.play().catch(() => {});
  if (!reg) return;
  if (idle() && renewed) location.reload(); else if (idle() && reg.waiting) reg.waiting.postMessage('take over'); else reg.update().catch(() => {});
});
if ('serviceWorker' in navigator && !PREVIEW) {
  const sw = navigator.serviceWorker; let had = !!sw.controller;
  sw.addEventListener('controllerchange', () => { renewed = had; had = true; if (renewed && idle()) location.reload(); });
  addEventListener('load', () => sw.register('sw.js', { updateViaCache: 'none' }).then((r) => { reg = r; if (r.active) { r.active.postMessage('fill'); return r.update(); } }).catch(() => {}));
}
}
