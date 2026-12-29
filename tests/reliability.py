# Every bug found while hardening the app, in Chrome's and Safari's engines.
#   python3 tests/reliability.py                    both engines
#   python3 tests/reliability.py -e webkit -k date  one engine, tests whose name has "date"
#   python3 tests/reliability.py --root ../old      run them on another copy of the app
# Needs: pip install playwright, playwright install webkit, and Google Chrome.
import argparse, base64, datetime as dt, json, os, re, sys, threading, time, traceback
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Site, launch, state, REPO, KEY

ap = argparse.ArgumentParser(); ap.add_argument('-e', default='both'); ap.add_argument('-k', default=''); ap.add_argument('--root', default=REPO); ap.add_argument('-v', action='store_true')
A = ap.parse_args(); ROOT = os.path.abspath(A.root)
TESTS = []
def test(name, only=None):
    def f(fn): TESTS.append((name, fn, only)); return fn
    return f

NEW_MOVE = "{ id: 'chest-press', name: 'Seated chest press machine', sets: 3, reps: 10, load: true, step: 5, cue: 'Slow and steady.' },"
def add_move(day, move=NEW_MOVE):   # what Tanner will do to program.js
    return lambda s: re.sub(r"(\n    %s: \{[^\n]*moves: \[)" % day, lambda m: m.group(1) + '\n' + move, s)


class Phone:
    """One iPhone with the app on it."""
    def __init__(self, browser, site, data=None, raw=None, extra=None, now=None, tz='America/New_York', size=(390, 844), sw=False, motion='reduce', scheme='light', touch=True):
        ls = [{'name': k, 'value': v} for k, v in (extra or {}).items()]
        if data is not None: raw = json.dumps(data)
        if raw is not None: ls.append({'name': KEY, 'value': raw})
        self.site = site
        self.c = browser.new_context(viewport={'width': size[0], 'height': size[1]}, has_touch=touch, timezone_id=tz, locale='en-US', color_scheme=scheme, reduced_motion=motion,
            service_workers='allow' if sw else 'block', device_scale_factor=2, storage_state={'cookies': [], 'origins': [{'origin': site.url.rstrip('/'), 'localStorage': ls}]})
        self.g = self.c.new_page(); self.errors = []
        self.g.on('pageerror', lambda e: self.errors.append(str(e)))
        if now: self.g.clock.install(time=now)
        self.now = now
        self.open()
    def open(self, hash=''):
        self.g.goto(self.site.url + hash); self.g.wait_for_selector('.hero', state='attached', timeout=6000); self.wait(120)
    def cold(self):                    # swiped away and opened again
        self.g.close(); time.sleep(.4); self.g = self.c.new_page(); self.g.on('pageerror', lambda e: self.errors.append(str(e))); self.open()
    def wait(self, ms):
        if self.now: self.g.clock.run_for(ms)
        else: self.g.wait_for_timeout(ms)
    def at(self, when):                # the clock moves on while the phone is locked
        self.g.clock.pause_at(when) if False else self.g.clock.set_system_time(when)
    def resume(self): self.g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"); self.wait(60)
    def js(self, s, *a): return self.g.evaluate(s, *a)
    def raw(self, k=KEY): return self.js('k=>localStorage.getItem(k)', k)
    @property
    def s(self): return json.loads(self.raw() or '{}')
    @property
    def view(self): return self.js("document.body.classList.contains('open')")
    def tap(self, sel, ms=60): self.g.locator(sel).first.dispatch_event('click') if self.now else self.g.locator(sel).first.tap(timeout=4000); self.wait(ms)
    def go(self, day): self.tap(f'[data-go="{day}"]', 600)
    def back(self): self.tap('[data-back]', 600)
    def set(self, m, i): self.tap(f'[data-set="{m}:{i}"]', 450)
    def on(self, m): return self.js("m=>[...document.querySelectorAll(`#m-${m} .st`)].map(b=>b.classList.contains('on'))", m)
    def home(self): return self.js("document.querySelector('#home').innerText")
    def close(self): self.c.close()


def L(d, day='home', **moves): return {'d': d, 'day': day, 'moves': {k.replace('_', '-'): v for k, v in moves.items()} or {'rock-back': {'r': [8]}}}
def eq(a, b, why=''): assert a == b, f'{why} got {a!r}, wanted {b!r}'
NY = dt.timezone(dt.timedelta(hours=-5))
def ny(y, m, d, H=0, M=0): return dt.datetime(y, m, d, H, M, tzinfo=NY)
def ms(t): return int(t.timestamp() * 1000)
GYM_A = {'box-squat': {'w': 20, 'n': 8, 'r': [8, None]}, 'bridge': {'n': 10, 'r': [None, None]}, 'standing-turn': {'n': 5, 'r': [None, None]}}
def active(day='a', last=None, moves=None, **k): return {'day': day, 'last': last or int(time.time() * 1000), 'moves': json.loads(json.dumps(moves or GYM_A)), **k}

# ---------------------------------------------------------------- 1. looking at another day
@test('look: opening another day does not file the one in progress')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.set('box-squat', 0); p.back(); p.go('b'); p.back()
    eq(p.s['log'], [], 'log'); p.go('a'); eq(p.on('box-squat'), [True, False]); return p

@test('look: home routine and gym day can both be in progress, and finish separately')
def _(b, site):
    p = Phone(b, site); p.go('home'); p.set('rock-back', 0); p.back(); p.go('a'); p.set('bridge', 0); p.back()
    h = p.home(); assert 'Continue' in h and h.count('In progress') + h.count('IN PROGRESS') == 2, h
    p.go('home'); eq(p.on('rock-back'), [True]); p.tap('[data-finish]', 900); p.tap('.fin button', 700)
    eq([l['day'] for l in p.s['log']], ['home']); assert 'Continue' in p.home()
    p.go('a'); eq(p.on('bridge'), [True, False]); p.tap('[data-finish]', 900); p.tap('.fin button', 700)
    eq([l['day'] for l in p.s['log']], ['home', 'a']); p.g.reload(); p.wait(200); assert 'Continue' not in p.home(); return p

@test('look: both open sessions survive closing the app')
def _(b, site):
    p = Phone(b, site); p.go('home'); p.set('rock-back', 0); p.back(); p.go('b'); p.set('carry', 0); p.open(); eq(p.s['log'], [])
    p.go('home'); eq(p.on('rock-back'), [True]); p.back(); p.go('b'); eq(p.on('carry'), [True, False]); return p

@test('look: other gym day in progress is marked and opens')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.set('bridge', 0); p.back(); p.go('b'); p.set('carry', 0); p.back()
    eq(p.s['log'], []); eq(len(re.findall('(?i)in progress', p.home())), 2); return p

@test('look: discarding one day leaves the other alone')
def _(b, site):
    p = Phone(b, site); p.go('home'); p.set('rock-back', 0); p.back(); p.go('a'); p.set('bridge', 0)
    p.tap('[data-drop]', 900); p.tap('[data-drop]', 700); eq(p.view, False); p.go('home'); eq(p.on('rock-back'), [True]); eq(p.s['log'], []); return p

@test('look: a weight typed before the first set is kept after looking at another day')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.tap('[data-ed="box-squat"]', 500); p.g.fill('#i-box-squat-w', '35'); p.back(); p.go('b'); p.back(); p.go('a')
    assert '35' in p.g.inner_text('#m-box-squat .val'); return p

# ---------------------------------------------------------------- 2. program changes
@test('program: a move added while his session is open')
def _(b, site):
    site.edits['program.js'] = add_move('a'); p = Phone(b, site, state(active=active())); eq(p.errors, [])
    p.go('a'); eq(p.errors, []); eq(p.on('chest-press'), [False] * 3); eq(p.on('box-squat'), [True, False], 'old ticks')
    p.set('chest-press', 0); p.tap('[data-finish]', 900); eq(sorted(p.s['log'][0]['moves']), ['box-squat', 'chest-press']); return p

@test('program: a move removed, or its number of sets changed, while his session is open')
def _(b, site):
    site.edits['program.js'] = lambda s: re.sub(r"\{ id: 'bridge'.*?\},\n", '', s, flags=re.S).replace("name: 'Goblet squat to a box', sets: 2", "name: 'Goblet squat to a box', sets: 3")
    m = json.loads(json.dumps(GYM_A)); m['bridge']['r'] = [10, 10]
    p = Phone(b, site, state(active=active(moves=m))); p.go('a'); eq(p.errors, []); eq(p.on('box-squat'), [True, False, False])
    p.tap('[data-finish]', 900); eq(p.s['log'][0]['moves']['bridge'], {'r': [10, 10]}, 'removed move he did'); return p

@test('program: his open day was renamed away')
def _(b, site):
    site.edits['program.js'] = lambda s: s.replace('    a: { name', '    c: { name')
    p = Phone(b, site, state(active=active())); eq(p.errors, []); assert 'Dad' in p.home(); eq(p.s['log'][0]['day'], 'a'); p.go('progress'); eq(p.errors, []); return p

@test('program: fewer steps in a goal')
def _(b, site):
    site.edits['program.js'] = lambda s: s.replace("'Mid-shin', 'Ankles'", "'Ankles'"); p = Phone(b, site, state(goals={'reach': 3})); p.go('progress'); eq(p.errors, []); assert 'Ankles' in p.g.inner_text('[data-goal=reach]'); return p

@test('program: a move with no picture lines up like the others')
def _(b, site):
    site.edits['program.js'] = add_move('a'); p = Phone(b, site); p.go('a')
    r = lambda i: p.js("i=>document.querySelector(`#m-${i} .hd .x`).getBoundingClientRect().right", i); assert abs(r('chest-press') - r('bridge')) < 1, (r('chest-press'), r('bridge')); return p

@test('program: his real days open, log, carry a shared lift over, and list it once in Progress')
def _(b, site):
    site.program = None; p = Phone(b, site)
    for day in ('a', 'b'):
        p.go(day); n = p.js('d=>PROGRAM.days[d].moves.map(m=>m.id)', day); eq(p.js("[...document.querySelectorAll('.mv')].map(m=>m.id.slice(2))"), n)
        if day == 'a': p.tap('[data-ed="pulldown"]', 500); p.g.fill('#i-pulldown-w', '90')
        else: assert '90' in p.g.inner_text('#m-pulldown .val'), p.g.inner_text('#m-pulldown .val')
        for m in n: p.set(m, 0); p.set(m, 1)
        eq(p.js("document.querySelector('.cnt').textContent"), f'{len(n)} of {len(n)}'); p.tap('[data-finish]', 900); eq(sorted(p.s['log'][-1]['moves']), sorted(n)); p.tap('.fin button', 700)
    p.go('progress'); names = p.js("[...document.querySelectorAll('.lift b')].map(b=>b.textContent)"); eq(len(names), len(set(names)), 'listed twice'); assert 'Lat pulldown' in names; return p

@test('program: Tuesday and Thursday gym days follow the calendar, not turns')
def _(b, site):
    site.program = None; G = {'curl': {'r': [10]}}; T = lambda d, k: {'d': f'2026-{d}' if d[0] == '1' else f'2027-{d}', 'day': k, 'moves': G}
    for when, log, want in (
        (ny(2026, 12, 28, 9), [], 'a'), (ny(2026, 12, 29, 9), [], 'a'), (ny(2026, 12, 30, 9), [], 'b'), (ny(2026, 12, 31, 9), [], 'b'), (ny(2027, 1, 1, 9), [], 'a'),
        (ny(2026, 12, 28, 18), [T('12-28', 'a')], 'b'),                       # Tuesday's done a day early
        (ny(2026, 12, 29, 18), [T('12-29', 'a')], 'b'),
        (ny(2026, 12, 31, 18), [T('12-29', 'a'), T('12-31', 'b')], 'a'),
        (ny(2027, 1, 5, 9), [T('12-29', 'a')], 'a'),                          # missed Thursday: Tuesday is still Tuesday
        (ny(2027, 1, 7, 9), [T('12-31', 'b')], 'b')):
        p = Phone(b, site, state(log=log), now=when); eq(p.js("document.querySelector('.hero').dataset.go"), want, str(when.date())); t = p.js("document.querySelector('.hero').textContent")
        assert {'a': 'Tuesday', 'b': 'Thursday'}[want] in t and 'Day ' not in p.home(), t
        if when.day != 7: p.close()
    return p

@test('program: a session open on the first program survives the change to the new one')
def _(b, site):
    site.program = None; m = json.loads(json.dumps(GYM_A)); m['bridge']['r'] = [10, 10]
    p = Phone(b, site, state(log=HIST, active=active(moves=m))); p.go('a'); eq(p.errors, []); eq(p.on('box-squat'), [True, False]); eq(p.on('kickback'), [False, False])
    p.tap('[data-finish]', 900); eq(p.s['log'][-1]['moves'], {'box-squat': {'r': [8], 'w': 20}, 'bridge': {'r': [10, 10]}}); eq(p.s['log'][:2], HIST); return p

# ---------------------------------------------------------------- cardio
def flat(s): return ' '.join(s.split())
def cardio(b, site, *a, **k): site.program = None; return Phone(b, site, *a, **k)
@test('cardio: one machine logs its minutes, shows in the week, and is remembered')
def _(b, site):
    p = cardio(b, site, state(log=HIST)); p.go('cardio'); p.tap('[data-step="bike:n:1"]'); p.tap('[data-step="bike:n:1"]'); eq(p.s['active']['moves']['bike']['r'], [None], 'changing the time logs nothing'); p.set('bike', 0)
    eq(p.js("document.querySelector('.cnt').textContent"), '22 min'); p.tap('[data-step="bike:n:-1"]'); eq(p.js("document.querySelector('.cnt').textContent"), '21 min', 'a change after logging corrects it')
    p.tap('[data-finish]', 900); assert '21 minutes of cardio' in p.g.inner_text('.fin'); p.tap('.fin button', 700); eq(p.s['log'][-1]['day'], 'cardio'); eq(p.s['log'][-1]['moves'], {'bike': {'r': [21]}}); eq(p.s['log'][:-1], HIST)
    assert 'Cardio 21 min' in flat(p.home()) and 'Done today, 21 min' in p.home(), p.home(); eq(p.js("document.querySelectorAll('.wk .days .m.c').length"), 1)
    p.go('cardio'); eq(p.js("document.querySelector('#m-bike .st span').textContent"), '21'); assert 'Last time 21 min' in p.g.inner_text('#m-bike'); return p
@test('cardio: twice in a day adds up, and never counts as a gym or home day or changes what is next')
def _(b, site):
    p = cardio(b, site); up = p.js("document.querySelector('.hero').dataset.go")
    for m, more in (('treadmill', ''), ('stairmaster', ', 30 this week')): p.go('cardio'); p.set(m, 0); p.tap('[data-finish]', 900); assert more in p.g.inner_text('.fin'); p.tap('.fin button', 700)
    t = flat(p.home()); assert 'Gym 0 of 2 Home 0 of 4 Cardio 30 min' in t, t; eq(p.js("document.querySelector('.hero').dataset.go"), up); p.go('progress'); eq(p.js("document.querySelector('.cw .now b').textContent"), '30'); eq(p.js("document.querySelectorAll('.lift').length"), 0); return p
@test('cardio: a walk logs, and a second one the same day adds up')
def _(b, site):
    p = cardio(b, site)
    for _ in range(2): p.go('cardio'); p.set('walk', 0); p.tap('[data-finish]', 900); p.tap('.fin button', 700)
    eq([l['moves'] for l in p.s['log']], [{'walk': {'r': [20]}}] * 2); assert 'Cardio 40 min' in flat(p.home()) and 'Done today, 40 min' in p.home(), p.home(); return p
@test('cardio: open beside a gym day, both survive closing the app and finish separately')
def _(b, site):
    p = cardio(b, site); p.go('a'); p.set('box-squat', 0); p.back(); p.go('cardio'); p.set('elliptical', 0); p.back(); p.open(); assert 'Continue' in p.home() and 'In progress' in p.home()
    p.go('cardio'); eq(p.on('elliptical'), [True]); p.tap('[data-finish]', 900); p.tap('.fin button', 700); p.go('a'); eq(p.on('box-squat'), [True, False]); p.tap('[data-finish]', 900); eq([l['day'] for l in p.s['log']], ['cardio', 'a']); return p
@test('cardio: finish with nothing logged says so; the time stays between 1 and 999')
def _(b, site):
    p = cardio(b, site); p.go('cardio'); p.tap('[data-finish]', 200); assert 'Log' in p.g.inner_text('#toast'); eq(p.s['log'], []); p.js("()=>{for(let i=0;i<40;i++)document.querySelector('[data-step=\"stairmaster:n:-1\"]').click()}"); eq(p.s['active']['moves']['stairmaster']['n'], 1)
    p.js("()=>{for(let i=0;i<1100;i++)document.querySelector('[data-step=\"stairmaster:n:1\"]').click()}"); eq(p.s['active']['moves']['stairmaster']['n'], 999); return p
@test('cardio: holding + keeps going, stops on release, and one tap is one minute')
def _(b, site):
    p = cardio(b, site); p.go('cardio'); n = lambda: p.s['active']['moves']['treadmill']['n']; box = p.g.locator('[data-step="treadmill:n:1"]').bounding_box(); p.g.mouse.move(box['x'] + 20, box['y'] + 20)
    p.g.mouse.down(); p.g.mouse.up(); p.wait(700); eq(n(), 21); p.g.mouse.down(); p.wait(1500); p.g.mouse.up(); v = n(); assert v > 25, v; p.wait(500); eq(n(), v, 'kept going'); p.g.mouse.down(); p.g.mouse.up(); p.wait(100); eq(n(), v + 1); return p
@test('cardio: left open for days, files under the day he did it; a backup brings it back')
def _(b, site):
    p = cardio(b, site, now=ny(2026, 12, 28, 9)); p.go('cardio'); p.set('treadmill', 0); p.at(ny(2026, 12, 30, 9)); p.open(); eq([(l['d'], l['day']) for l in p.s['log']], [('2026-12-28', 'cardio')]); t = json.dumps(p.s); p.js('localStorage.clear()'); p.open(); restore(p, t); assert 'Cardio 20 min' in flat(p.home()); return p
@test('cardio: nothing cut off or too small on any phone or text size')
def _(b, site):
    out = []; d = str(dt.date.today()); log = HIST + [L(d, 'cardio', treadmill={'r': [120]}, stairmaster={'r': [15]}), L(d)]
    for w, h, px in [(*z, 0) for z in SIZES] + [(w, h, x) for w, h in ((320, 568), (375, 667), (390, 844)) for x in (20, 23, 53)]:
        if px: text_size(site, px)
        p = cardio(b, site, state(log=log, text='phone' if px else ''), size=(w, h))
        for v in ('', 'cardio', 'progress'):
            if v: p.go(v)
            if v == 'cardio': p.set('treadmill', 0); p.set('elliptical', 0)
            out += [f'{w}x{h} text {px} {v or "front"}: {x}' for x in p.js("""v=>{const r=document.querySelector(v?'#sheet':'#home'),o=[];if(r.scrollWidth>r.clientWidth)o.push('scrolls sideways');
              r.querySelectorAll('button,b,span,small,em,h3,i.m').forEach(e=>{const b=e.getBoundingClientRect();if(!b.width||e.closest('[inert],.pick,.th,.demo'))return;const c=e.closest('.st,.pan,.wk,.row')?.getBoundingClientRect();if(b.left<-1||b.right>innerWidth+1||(c&&(b.left<c.left-1||b.right>c.right+1)))o.push('sticks out '+(e.textContent||e.className).slice(0,20));if(e.tagName==='BUTTON'&&(b.height<43.5||b.width<43.5))o.push('small '+e.textContent.slice(0,20))});return o}""", v)]
            if v: p.back()
        eq(p.errors, []); p.close()
    eq(out, [])

# ---------------------------------------------------------------- something he forgot
def back(n): return str(dt.date.today() - dt.timedelta(days=n))
@test('missed: yesterday\'s cardio goes under yesterday, and today is untouched')
def _(b, site):
    p = cardio(b, site, state(log=[L(back(9))])); p.go('missed'); eq(p.js("document.querySelector('.dp .on').dataset.day"), back(1)); p.tap('[data-miss="cardio"]', 700); assert 'Yesterday' in p.g.inner_text('.wb'); p.set('walk', 0); p.tap('[data-finish]', 900)
    assert 'Saved for yesterday' in p.g.inner_text('.fin'); p.tap('.fin button', 700); eq([(l['d'], l['day']) for l in p.s['log']], [(back(9), 'home'), (back(1), 'cardio')]); assert 'Done today' not in p.home(); p.go('cardio'); assert 'Today' in p.g.inner_text('.wb'), 'the next one is for today'; return p
@test('missed: any of the last six days, for every kind of session')
def _(b, site):
    p = cardio(b, site); want = []
    for n, day in ((2, 'home'), (6, 'a'), (4, 'b'), (5, 'cardio')):
        p.go('missed'); p.tap(f'[data-day="{back(n)}"]'); p.tap(f'[data-miss="{day}"]', 700); m = p.js('d=>PROGRAM.days[d].moves[0].id', day); p.set(m, 0); p.tap('[data-finish]', 900); p.tap('.fin button', 700); want.append((back(n), day))
    eq([(l['d'], l['day']) for l in p.s['log']], sorted(want)); return p
@test('missed: the day can be changed inside a session, before or after logging, and back to today')
def _(b, site):
    p = cardio(b, site); p.go('cardio'); p.set('bike', 0); p.tap('[data-when]', 500); p.tap(f'[data-day="{back(3)}"]', 300); eq(p.on('bike'), [True], 'keeps what he logged'); p.open(); p.go('cardio'); assert 'Today' not in p.g.inner_text('.wb'), 'remembered'
    p.tap('[data-when]', 500); p.tap(f'[data-day="{back(0)}"]', 300); assert 'Today' in p.g.inner_text('.wb'); p.tap('[data-when]', 500); p.tap(f'[data-day="{back(2)}"]', 300); p.tap('[data-finish]', 900); eq([l['d'] for l in p.s['log']], [back(2)]); return p
@test('missed: backing out leaves nothing behind, and an open session is never moved by it')
def _(b, site):
    p = cardio(b, site); p.go('missed'); p.tap('[data-miss="a"]', 700); p.back(); p.go('a'); assert 'Today' in p.g.inner_text('.wb'); p.set('box-squat', 0); p.back(); p.go('missed'); p.tap('[data-miss="a"]', 300); assert 'open' in p.g.inner_text('#toast'); p.back(); p.go('a'); assert 'Today' in p.g.inner_text('.wb'); p.tap('[data-finish]', 900); eq([l['d'] for l in p.s['log']], [back(0)]); return p
@test('missed: one left open overnight still files under the day he picked; last week says that week')
def _(b, site):
    p = cardio(b, site, now=ny(2026, 12, 28, 21)); p.go('missed'); p.tap('[data-day="2026-12-26"]'); p.tap('[data-miss="cardio"]', 700); p.set('walk', 0); p.at(ny(2026, 12, 29, 8)); p.open(); eq([l['d'] for l in p.s['log']], ['2026-12-26'])
    p.go('missed'); p.tap('[data-day="2026-12-27"]'); p.tap('[data-miss="home"]', 700); p.set('rock-back', 0); p.tap('[data-finish]', 900); assert 'that week' in p.g.inner_text('.fin'), p.g.inner_text('.fin'); return p
@test('missed: nothing cut off or too small on any phone or text size')
def _(b, site):
    out = []
    for w, h, px in [(*z, 0) for z in SIZES] + [(w, h, x) for w, h in ((320, 568), (390, 844)) for x in (20, 23, 53)]:
        if px: text_size(site, px)
        p = cardio(b, site, state(text='phone' if px else ''), size=(w, h))
        for v in ('missed', 'a', 'settings'):
            p.go(v)
            if v == 'a': p.tap('[data-when]', 600)
            out += [f'{w}x{h} text {px} {v}: {x}' for x in p.js("""()=>{const r=document.querySelector('#sheet'),o=[];if(r.scrollWidth>r.clientWidth)o.push('scrolls sideways');r.querySelectorAll('.dp button,.wb,.dp b,.dp small,.row,.row b,.cbox *').forEach(e=>{const b=e.getBoundingClientRect(),c=e.closest('button')?.getBoundingClientRect();if(!b.width)return;if(b.left<-1||b.right>innerWidth+1||(c&&(b.left<c.left-1||b.right>c.right+1||b.bottom>c.bottom+1)))o.push('sticks out '+e.textContent.slice(0,20));if(e.tagName==='BUTTON'&&(b.height<43.5||b.width<43.5))o.push('small '+e.textContent.slice(0,20))});return o}""")]
            p.back()
        eq(p.errors, []); p.close()
    eq(out, [])

# ---------------------------------------------------------------- automatic backup
# Stands in for the Gym Sync script (strength-rebuild/drive-sync/Code.gs).
CODE = lambda key='k1', app='dad': 'GS1.' + base64.b64encode(json.dumps({'u': 'https://script.google.com/macros/s/TEST/exec', 'k': key, 'a': app}).encode()).decode()
class Drive:
    def __init__(self, state=None): self.state, self.posts, self.down, self.key = state, [], False, 'k1'
    def on(self, p):
        def h(route):
            q = route.request
            if self.down: return route.abort()
            if q.method == 'GET': a = {'ok': False, 'error': 'bad-key'} if f'key={self.key}&' not in q.url else {'ok': True, 'state': self.state} if self.state else {'ok': False, 'error': 'empty'}
            else:
                m = json.loads(q.post_data); st = m['state']
                if m['key'] != self.key: a = {'ok': False, 'error': 'bad-key'}
                elif self.state and len(self.state['log']) > len(st['log']): a = {'ok': False, 'error': 'behind'}
                else: self.state = json.loads(json.dumps(st)); self.posts.append(st); a = {'ok': True}
            route.fulfill(status=200, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'}, body=json.dumps(a))
        p.c.route('https://script.google.com/**', h); return self
def turn_on(p, code=None): p.go('settings'); p.g.fill('#code', code or CODE()); p.tap('[data-connect]', 900)
@test('backup: turned on once, it saves by itself after every session')
def _(b, site):
    p = cardio(b, site, state(log=HIST)); d = Drive().on(p); turn_on(p); assert 'Backed up' in p.g.inner_text('#backup'), p.g.inner_text('#backup'); eq(d.state['log'], HIST); assert p.g.locator('[data-copy]').count() == 0; p.back()
    p.go('cardio'); p.set('walk', 0); eq(len(d.posts), 1, 'nothing sent mid-session'); p.tap('[data-finish]', 1200); eq(d.state['log'], p.s['log']); eq(len(d.state['log']), 3); assert 'active' not in d.state and d.state['names']['walk']['name'] == 'Outdoor walk'
    n = len(d.posts); p.open(); p.wait(500); eq(len(d.posts), n, 'sends nothing when nothing changed'); assert 'k1' not in json.dumps(d.state) and 'k1' not in p.raw(); return p
@test('backup: no signal at the gym, it goes at the next open')
def _(b, site):
    p = cardio(b, site, state(log=HIST)); d = Drive().on(p); turn_on(p); p.back(); d.down = True; p.go('cardio'); p.set('bike', 0); p.tap('[data-finish]', 900); p.tap('.fin button', 700); eq(len(p.s['log']), 3); p.go('settings'); assert 'Waiting' in p.g.inner_text('#backup'); p.back(); eq(len(d.state['log']), 2); d.down = False; p.open(); p.wait(700); eq(len(d.state['log']), 3); return p
@test('backup: a new phone gets his whole history back, and keeps what it had')
def _(b, site):
    new = [L(back(0), 'cardio', walk={'r': [20]})]
    for mine in ([], new):
        p = cardio(b, site, state(log=mine)); d = Drive(state(log=HIST, goals={'reach': 2})).on(p); turn_on(p); eq(p.s['log'], HIST + mine); eq(d.state['log'], HIST + mine); eq(p.s['goals'], {'reach': 2}); eq(p.errors, []); p.close()
    p = cardio(b, site, state(log=new)); d = Drive(state(log=HIST[:1])).on(p); d.down = True; turn_on(p); p.back(); d.down = False; p.open(); p.wait(700); eq(d.state['log'], HIST[:1] + new, 'turned on without signal'); return p
@test('backup: a wrong code changes nothing, a stopped one says so and asks for a new one')
def _(b, site):
    p = cardio(b, site, state(log=HIST)); d = Drive().on(p)
    for bad in ('hello', CODE(app='sr'), CODE('nope')): turn_on(p, bad); assert p.g.locator('#code').count() == 1; eq(d.posts, []); p.back()
    turn_on(p); p.back(); d.key = 'k2'; p.go('home'); p.set('rock-back', 0); p.tap('[data-finish]', 900); p.tap('.fin button', 700); p.go('settings'); assert 'stopped working' in p.g.inner_text('#backup'); p.back(); turn_on(p, CODE('k2')); eq(len(d.state['log']), 3); return p

@test('program: every clip in the program is in the offline list, and the files exist', only='chrome')
def _(b, site):
    prog, sw, app = (open(os.path.join(ROOT, f)).read() for f in ('program.js', 'sw.js', 'app.js'))
    clips = set(re.findall(r"clip: '(\w+)'", prog)); listed = set(re.findall(r"'(\w+)'", re.search(r'CLIPS = \[(.*?)\]', sw).group(1)))
    assert clips <= listed, clips - listed
    for c in clips:
        for x in ('mp4', 'jpg', 'webp'): assert os.path.exists(f'{ROOT}/clips/{c}.{x}'), (c, x)
    eq('dad-v' + re.search(r"VERSION = '([^']+)'", app).group(1), re.search(r"CACHE = '([^']+)'", sw).group(1), 'versions'); 
    for part in re.split(r"\n    \w+: \{ name", prog.split('goals:')[0]): ids = re.findall(r"\{ id: '([\w-]+)'", part); eq(len(ids), len(set(ids)), 'ids within a day')

# ---------------------------------------------------------------- 3. his data
HIST = [L('2026-12-01', 'a', box_squat={'r': [8, 8], 'w': 20}), L('2026-12-03')]
@test('data: unreadable history is kept, not overwritten')
def _(b, site):
    bad = json.dumps(state(log=HIST))[:-30]; p = Phone(b, site, raw=bad); p.go('home'); p.set('rock-back', 0); p.back()
    all = p.js('JSON.stringify(Object.values({...localStorage}))'); assert json.dumps(json.dumps(bad))[1:-1] in json.dumps(all) or bad in ''.join(json.loads(all)) or any(bad in str(json.loads(x)) for x in json.loads(all) if x[:1] == '['), 'bad copy is gone'; return p

@test('data: a last-good copy brings his history back')
def _(b, site):
    p = Phone(b, site, state(log=HIST)); p.go('home'); p.set('rock-back', 0); p.tap('[data-finish]', 900); p.tap('.fin button', 700); eq(len(p.s['log']), 3)
    p.js("k=>localStorage.setItem(k, localStorage.getItem(k).slice(0, 90))", KEY); p.open(); eq(len(p.s['log']), 3, 'after damage'); eq(p.errors, [])
    p.js("k=>localStorage.removeItem(k)", KEY); p.open(); p.go('progress'); assert 'Goblet' in p.g.inner_text('#sheet'), 'after the key vanished'; return p

for n, raw in {'null': 'null', 'a list': '[]', 'log is not a list': '{"log":5}', 'text': '"hi"', 'empty': '', 'goals null': json.dumps(state(goals=None, log=HIST)), 'moves null': json.dumps(state(log=[{'d': '2026-12-01', 'day': 'a', 'moves': None}] + HIST)),
               'a set list missing': json.dumps(state(log=[{'d': '2026-12-01', 'day': 'a', 'moves': {'box-squat': {}}}] + HIST)), 'broken session': json.dumps(state(log=HIST, active={'day': 'a'})), 'null entry': json.dumps(state(log=[None] + HIST))}.items():
    @test(f'data: odd saved data opens ({n})')
    def _(b, site, raw=raw):
        p = Phone(b, site, raw=raw); p.go('a'); p.set('box-squat', 0); eq(p.on('box-squat'), [True, False]); p.back(); p.go('progress'); eq(p.errors, [])
        if 'box-squat' in raw: assert len([l for l in p.s['log'] if l and l['moves']]) >= 2, 'good days lost'
        return p

@test('data: old saved shape opens and keeps its session')
def _(b, site):
    p = Phone(b, site, state(log=HIST, goals={'reach': 2}, theme='dark', active=active())); p.go('a'); eq(p.on('box-squat'), [True, False]); p.set('box-squat', 1); p.tap('[data-finish]', 900)
    s = p.s; eq(len(s['log']), 3); eq(s['log'][-1]['moves'], {'box-squat': {'r': [8, 8], 'w': 20}}); eq(s['goals'], {'reach': 2}); eq(s['theme'], 'dark'); eq(s['log'][:2], HIST); return p

@test('data: storage full while filing an old session does not stop the app opening')
def _(b, site):
    p = Phone(b, site, state(active=active(last=int(time.time() * 1000) - 3 * 864e5))); p.js("k=>localStorage.setItem(k, k2)".replace('k2', json.dumps(json.dumps(state(active=active(last=1700000000000))))), KEY)
    p.g.add_init_script("Storage.prototype.setItem = function(){ throw new DOMException('full','QuotaExceededError') }"); p.open(); eq(p.errors, []); assert 'Dad' in p.home(); return p

@test('data: he is told when finishing could not be saved')
def _(b, site):
    p = Phone(b, site); p.go('home'); p.js("()=>{Storage.prototype.setItem = function(){ throw new DOMException('full','QuotaExceededError') }}"); p.set('rock-back', 0); p.wait(3000); p.tap('[data-finish]', 300)
    assert p.js("document.querySelector('#toast').classList.contains('on')"), 'no message'; return p

def by_hand(p): p.go('settings'); p.js("document.querySelector('#backup details').open=true")
def restore(p, text): by_hand(p); p.tap('[data-paste]', 200); p.g.fill('#bk', text); p.tap('[data-restore]', 700)
@test('backup: copy, wipe, restore gives everything back')
def _(b, site):
    p = Phone(b, site, state(log=HIST, goals={'reach': 2}, theme='dark')); p.js("navigator.clipboard ? 0 : 0"); p.js("Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:t=>{window.__c=t;return Promise.resolve()}}})")
    by_hand(p); p.tap('[data-copy]', 200); t = p.js('window.__c'); p.js('localStorage.clear()'); p.open(); eq(p.raw(), None); restore(p, t); eq(p.view, False); s = p.s; eq((s['log'], s['goals'], s['theme']), (HIST, {'reach': 2}, 'dark'))
    eq(p.js('document.documentElement.dataset.theme'), 'dark', 'theme shows at once'); return p

@test('backup: a text message that curled the quotes or added words still restores')
def _(b, site):
    t = json.dumps(state(log=HIST)); i = 0; q = ''
    for ch in t:
        if ch == '"': q += '“”'[i % 2]; i += 1
        else: q += ch
    p = Phone(b, site); restore(p, 'Here you go Dad:\n' + q + '\n'); eq(p.s['log'], HIST); return p

@test('backup: a damaged backup is refused and changes nothing')
def _(b, site):
    p = Phone(b, site, state(log=HIST))
    for bad in ('nope', '{}', '[]', 'null', json.dumps(state(log=HIST))[:-40], json.dumps({'log': [{'d': '2026-12-01', 'day': 'a', 'moves': None}]}), json.dumps({'log': [{'d': '2026-12-01', 'day': 'a', 'moves': {'box-squat': {}}}]})):
        p.g.evaluate("document.querySelector('#toast').classList.remove('on')")
        if not p.view: by_hand(p)
        p.js("document.querySelector('#pasted').hidden=false"); p.g.fill('#bk', bad); p.tap('[data-restore]', 500); eq(p.s['log'], HIST, bad[:40]); p.open()
    eq(p.errors, []); return p

@test('backup: one from before a day was renamed still restores')
def _(b, site):
    old = HIST + [L('2026-12-05', 'legs')]; p = Phone(b, site); restore(p, json.dumps(state(log=old))); eq(p.s['log'], old); p.go('progress'); eq(p.errors, []); return p

@test('backup: restoring keeps a copy of what it replaced')
def _(b, site):
    mine = HIST + [L('2026-12-20', 'b', carry={'r': [31, 32], 'w': 44})]; p = Phone(b, site, state(log=mine)); restore(p, json.dumps(state(log=HIST))); eq(p.s['log'], HIST)
    assert any('44' in v and '2026-12-20' in v for v in p.js('Object.values({...localStorage})')), 'replaced history is gone'; return p

# ---------------------------------------------------------------- 4 and 5. updates and weak wifi
def mark(v):   # stamp every core file with the version it came from
    return {'index.html': lambda s: s.replace('</head>', f'<meta name="b" content="{v}"></head>'), 'app.js': lambda s: f"window.__app='{v}';" + re.sub(r"VERSION = '[^']+'", f"VERSION = '{v}'", s), 'program.js': lambda s: f"window.__prog='{v}';" + s,
            'styles.css': lambda s: f':root{{--b:"{v}"}}' + s, 'sw.js': lambda s: re.sub(r"CACHE = '[^']+'", f"CACHE = 'dad-v{v}'", s)}
def parts(p): return p.js("[document.querySelector('meta[name=b]').content, window.__app, window.__prog, getComputedStyle(document.documentElement).getPropertyValue('--b').replace(/\"/g,'').trim()]")
def cached(p, name): return p.js("async n=>{const c=(await caches.keys()).filter(k=>k===n);if(!c.length)return -1;return (await (await caches.open(n)).keys()).length}", name)
def until(p, fn, s=12):
    t = time.time()
    while time.time() - t < s:
        try:
            if fn(): return True
        except Exception: pass
        p.g.wait_for_timeout(100)
    return False
FULL = 11 + 3 * len(re.findall(r"'\w+'", re.search(r'CLIPS = \[(.*?)\]', open(ROOT + '/sw.js').read()).group(1)))   # every file of the offline copy
def installed(b, site, v='1', **k):
    site.edits = mark(v); p = Phone(b, site, sw=True, **k); assert until(p, lambda: cached(p, f'dad-v{v}') >= FULL and p.js('!!navigator.serviceWorker.controller')), 'never installed'; p.open(); return p

@test('update: never mixes old and new files')
def _(b, site):
    p = installed(b, site); eq(parts(p), ['1'] * 4); site.edits = mark('2'); site.stamp = time.time(); seen = []
    site.hang = r'clips/|styles.css'                     # the new version is slow to arrive
    for _ in range(3): p.open(); seen.append(parts(p)); p.wait(300)
    site.hang = None; site.release.set()
    for _ in range(6): p.cold(); seen.append(parts(p)); p.wait(1200)
    for x in seen: eq(len(set(x)), 1, f'mixed {x}')
    eq(seen[-1], ['2'] * 4, 'newest arrives'); eq(p.errors, []); return p

@test('update: does not install a half-published version')
def _(b, site):
    p = installed(b, site); new = mark('2'); old = mark('1'); site.edits = {**new, 'program.js': old['program.js']}; site.stamps = {'program.js': time.time() - 86400}; site.stamp = time.time()
    for _ in range(3): p.open(); p.wait(700); eq(parts(p), ['1'] * 4)
    site.edits = new; site.stamps = {}
    assert until(p, lambda: (p.cold(), p.wait(900), parts(p) == ['2'] * 4)[2], 20), parts(p); return p

@test('update: arrives when he comes back to the app, but not in the middle of a session')
def _(b, site):
    p = installed(b, site); p.go('home'); p.set('rock-back', 0); site.edits = mark('2'); site.stamp = time.time(); p.resume()
    assert until(p, lambda: p.js('navigator.serviceWorker.getRegistration().then(r=>!!r.waiting)')), 'update not fetched'; p.resume(); p.wait(400); eq(p.js('window.__app'), '1'); eq(p.view, True); p.back(); p.resume()
    assert until(p, lambda: parts(p) == ['2'] * 4, 5), 'not picked up'; p.wait(200); assert re.search('(?i)in progress', p.home()); return p

@test('update: a dropped clip download does not lose the offline clips')
def _(b, site):
    p = installed(b, site); site.edits = mark('2'); site.stamp = time.time(); site.down = r'clips/'
    for _ in range(3): p.cold(); p.wait(900)
    eq(parts(p), ['1'] * 4); site.down = r'.'; p.cold(); eq(p.js("async()=>{const r=await Promise.all(['turn','carry'].map(n=>fetch('clips/'+n+'.mp4').then(r=>r.ok,()=>false)));return r}"), [True, True]); return p

@test('update: from version 1.0.0, the one first put on his phone')
def _(b, site):
    import subprocess, tempfile
    old = tempfile.mkdtemp(); t = subprocess.run(['git', '-C', REPO, 'archive', '238ab68'], capture_output=True)
    if t.returncode: print('       (skipped: 1.0.0 is not in this clone)'); return
    subprocess.run(['tar', '-x', '-C', old], input=t.stdout, check=True); site.root = old
    p = Phone(b, site, state(log=HIST, goals={'reach': 2}), sw=True); assert until(p, lambda: cached(p, 'dad-v1.0.0') >= 41); p.cold(); p.go('a'); p.set('box-squat', 0); p.back()
    site.root = ROOT; site.stamp = time.time(); v = re.search(r"VERSION = '([^']+)'", open(ROOT + '/app.js').read()).group(1)
    for _ in range(6):
        p.cold(); assert 'Continue' in p.home(), p.home(); p.wait(1800)
    p.go('settings'); assert v in p.g.inner_text('#sheet'), 'still old'; p.back(); eq(p.js('caches.keys()'), ['dad-v' + v]); p.go('a'); eq(p.on('box-squat'), [True, False]); p.tap('[data-finish]', 900); eq(len(p.s['log']), 3); eq(p.s['log'][:2], HIST); eq(p.s['goals'], {'reach': 2}); return p

@test('wifi: opens from the saved copy when the network hangs')
def _(b, site):
    p = installed(b, site); site.hang = r'.'; t = time.time(); p.g.goto(site.url, wait_until='commit', timeout=5000); p.g.wait_for_selector('.hero', timeout=5000); took = time.time() - t; assert took < 2, took; return p

@test('wifi: cold start with no network, sessions and every animation work')
def _(b, site):
    site.program = None
    p = installed(b, site); site.down = r'.'; p.cold()
    for day in ('home', 'a', 'b'):
        p.go(day); ms_ = p.js("[...document.querySelectorAll('.mv')].map(m=>m.id.slice(2))"); eq(len(ms_), p.js('d=>PROGRAM.days[d].moves.length', day))
        for m in ms_:
            p.tap(f'[data-show="{m}"]', 100); assert until(p, lambda: p.js("m=>{const v=document.querySelector(`#m-${m} video`);return v&&v.currentTime>.05&&getComputedStyle(v).opacity==='1'}", m), 6), m
            assert p.js("m=>[...document.querySelectorAll(`#m-${m} img`)].every(i=>i.naturalWidth>0)", m), m
        p.set(ms_[0], 0); p.back()
    eq(p.errors, []); eq(p.js("document.fonts.check('600 20px \"Barlow Condensed\"')"), True); return p

@test('wifi: an install cut off half way picks up where it stopped')
def _(b, site):
    site.edits = mark('1'); site.hang = r'clips/(b|c|f|h|p|r|s|t)\w+\.mp4'; p = Phone(b, site, sw=True); p.wait(1200); site.hang = None; site.release.set();
    assert until(p, lambda: (p.open(), p.wait(500), cached(p, 'dad-v1') >= FULL)[2], 25), cached(p, 'dad-v1'); return p

# ---------------------------------------------------------------- logging
@test('log: tap, untap, change reps and weight')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.set('box-squat', 0); p.set('box-squat', 0); eq(p.on('box-squat'), [False, False]); p.tap('[data-ed="box-squat"]', 500); p.g.fill('#i-box-squat-w', '22,5'); p.tap('[data-step="box-squat:n:1"]'); p.set('box-squat', 1); p.set('box-squat', 0)
    p.tap('[data-finish]', 900); eq(p.s['log'][0]['moves'], {'box-squat': {'r': [9, 9], 'w': 22.5}}); return p

@test('log: a bounced double tap on a set still counts as one tap')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.js("()=>{const b=document.querySelector('[data-set=\"bridge:0\"]');b.click();b.click()}"); eq(p.on('bridge'), [True, False]); p.wait(500); p.set('bridge', 0); eq(p.on('bridge'), [False, False], 'slow second tap'); return p

@test('log: double tap on Finish saves once and he sees the finish screen')
def _(b, site):
    p = Phone(b, site, size=(375, 667)); p.go('home'); p.set('rock-back', 0); p.js("document.querySelector('[data-finish]').scrollIntoView({block:'end'})"); p.wait(200)
    p.js("()=>{document.querySelector('[data-finish]').click();const f=document.querySelector('.fin button');f.click()}"); p.wait(200); eq(p.g.locator('.fin').count(), 1, 'finish screen'); eq(len(p.s['log']), 1); p.wait(800); p.tap('.fin button', 700); eq(p.g.locator('.fin').count(), 0); eq(p.view, False); eq(p.errors, []); return p

@test('log: double tap on Discard does not throw the session away')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.set('bridge', 0); p.js("()=>{const d=document.querySelector('[data-drop]');d.click();d.click()}"); p.wait(500); eq(p.view, True); eq(p.on('bridge'), [True, False]); p.wait(400); p.tap('[data-drop]', 600); eq(p.view, False); eq(p.s['active'], None); return p

@test('log: arming Discard on one day does not carry to another')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.set('bridge', 0); p.tap('[data-drop]', 100); p.back(); p.go('b'); p.set('carry', 0); p.tap('[data-drop]', 400); eq(p.view, True, 'still open'); return p

@test('log: finish with nothing ticked says so and saves nothing')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.tap('[data-finish]', 200); eq(p.s['log'], []); eq(p.view, True); return p

@test('log: two sessions of the same day in one day')
def _(b, site):
    p = Phone(b, site)
    for w in (20, 25):
        p.go('a'); p.tap('[data-ed="box-squat"]', 500); p.g.fill('#i-box-squat-w', str(w)); p.set('box-squat', 0); p.tap('[data-finish]', 900); p.tap('.fin button', 700)
    eq([l['moves']['box-squat']['w'] for l in p.s['log']], [20, 25]); assert 'Gym 1 of 2' in ' '.join(p.home().split()); p.go('a'); assert '25' in p.g.inner_text('#m-box-squat .val'); p.back(); p.go('progress'); eq(p.errors, []); assert 'Up 5 lb' in p.g.inner_text('#sheet'); return p

@test('log: silly numbers do not break the row')
def _(b, site):
    p = Phone(b, site, size=(320, 568)); p.go('a'); p.tap('[data-ed="box-squat"]', 500); p.g.fill('#i-box-squat-w', '123456789'); p.g.fill('#i-box-squat-n', '99999999'); p.set('box-squat', 0); eq(p.js("document.querySelector('#sheet').scrollWidth<=innerWidth"), True)
    c = p.js("[...document.querySelectorAll('#m-box-squat .st,#m-box-squat .val')].every(e=>e.scrollWidth<=e.clientWidth+1)"); assert c, 'numbers cut off'; return p

@test('log: a lift with no weight entered still shows in Progress')
def _(b, site):
    p = Phone(b, site, state(log=[L('2026-12-01', 'a', box_squat={'r': [8, 8]}), L('2026-12-08', 'a', box_squat={'r': [9, 9]})])); p.go('progress'); t = p.g.inner_text('#sheet'); assert 'Goblet' in t and 'Up 1 reps' in t, t; return p

@test('log: a thousand random taps never crash it or lose a day')
def _(b, site):
    # With a clip open, taps come 80 ms apart: closed within a few ms of opening, the video
    # player in the Linux build of Safari's engine deadlocks, in any version of the app.
    p = Phone(b, site, state(log=HIST)); r = p.js("""async key=>{let seed=SEED,clip=false,n=0,most=0,bad=[];const R=()=>(seed=(seed*16807)%2147483647)/2147483647,w=ms=>new Promise(r=>setTimeout(r,ms));navigator.clipboard&&Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.resolve()}});
      for(let i=0;i<1000;i++){const bs=[...document.querySelectorAll('button')].filter(b=>!b.closest('[inert]')&&!('restore'in b.dataset));const fin=document.querySelector('.fin button');const b=fin&&R()<.8?fin:bs[Math.floor(R()*bs.length)];if(R()<.04&&history.state)history.back();else if(b){clip='show'in b.dataset||clip&&!!document.querySelector('.mv.show');b.click()}
        const x=document.querySelector('.mv.ed input');if(x&&R()<.3){x.value=['','0','-4','abc','17,5','1e9','.'][Math.floor(R()*7)];x.dispatchEvent(new Event('input',{bubbles:true}))}if(R()<.05)document.dispatchEvent(new Event('visibilitychange'));
        await w(Math.max(clip?80:0,R()<.1?380:R()<.5?12:0));const raw=localStorage.getItem(key);const s=JSON.parse(raw);if(s.log.length<most)bad.push('lost '+i);most=Math.max(most,s.log.length);if(/null,"w"|NaN|undefined/.test(raw))bad.push('odd '+i)}return [most,bad]}""".replace('SEED', os.environ.get('SEED', '7')), KEY)
    eq(r[1], []); assert r[0] > 5, r; p.open(); assert 'Dad' in p.home(); return p

# ---------------------------------------------------------------- dates
@test('dates: a session that crosses midnight counts for the day he started')
def _(b, site):
    p = Phone(b, site, now=ny(2026, 12, 27, 23, 50)); p.go('a'); p.set('bridge', 0); p.at(ny(2026, 12, 28, 0, 10)); p.set('bridge', 1); p.tap('[data-finish]', 900); eq(p.s['log'][0]['d'], '2026-12-27')
    assert '1 of 2' in p.g.inner_text('.fin'), p.g.inner_text('.fin'); return p

@test('dates: left open for days, it files under the day he trained')
def _(b, site):
    p = Phone(b, site, state(active=active(last=ms(ny(2026, 12, 21, 9)))), now=ny(2026, 12, 27, 9)); eq([(l['d'], l['day']) for l in p.s['log']], [('2026-12-21', 'a')]); eq(p.s['active'], None); return p

@test('dates: every open session left for days is filed')
def _(b, site):
    p = Phone(b, site, now=ny(2026, 12, 21, 9)); p.go('home'); p.set('rock-back', 0); p.back(); p.go('a'); p.set('bridge', 0); p.at(ny(2026, 12, 24, 9)); p.resume(); eq(p.view, False); eq(sorted((l['d'], l['day']) for l in p.s['log']), [('2026-12-21', 'a'), ('2026-12-21', 'home')]); return p

@test('dates: last night left open does not swallow this morning')
def _(b, site):
    p = Phone(b, site, now=ny(2026, 12, 26, 21)); p.go('home'); p.set('rock-back', 0); p.at(ny(2026, 12, 27, 6)); p.resume(); p.open(); eq([l['d'] for l in p.s['log']], ['2026-12-26']); p.go('home'); eq(p.on('rock-back'), [False]); return p

@test('dates: morning session left open, back that evening without closing the app')
def _(b, site):
    p = Phone(b, site, now=ny(2026, 12, 27, 7)); p.go('home'); p.set('rock-back', 0); p.at(ny(2026, 12, 27, 18)); p.resume(); eq([l['d'] for l in p.s['log']], ['2026-12-27']); return p

@test('dates: greeting, date and week move on when he comes back')
def _(b, site):
    p = Phone(b, site, now=ny(2026, 12, 27, 9)); assert 'Good morning' in p.home(); p.at(ny(2026, 12, 27, 19)); p.resume(); assert 'Good evening' in p.home(), 'greeting'; p.at(ny(2026, 12, 28, 9)); p.resume(); assert 'Monday, December 28' in p.home(); return p

@test('dates: week and year change')
def _(b, site):
    log = [L('2026-12-27', 'a', bridge={'r': [10]}), L('2026-12-28', 'b', carry={'r': [30]}), L('2027-01-01', 'a', bridge={'r': [10]}), L('2027-01-03')]
    p = Phone(b, site, state(log=log), now=ny(2027, 1, 3, 12)); assert 'Gym 2 of 2 Home 1 of 4' in ' '.join(p.home().split()), p.home(); p.at(ny(2027, 1, 4, 0, 1)); p.resume(); assert 'Gym 0 of 2 Home 0 of 4' in ' '.join(p.home().split()); p.go('progress'); eq(p.js("document.querySelectorAll('.wks .l').length"), 3); return p

@test('dates: daylight saving weeks have seven different days')
def _(b, site):
    for now, tz in ((dt.datetime(2027, 3, 14, 6, 30, tzinfo=dt.timezone.utc), 'America/New_York'), (dt.datetime(2027, 3, 14, 7, 30, tzinfo=dt.timezone.utc), 'America/New_York'), (dt.datetime(2027, 11, 7, 5, 30, tzinfo=dt.timezone.utc), 'America/New_York'), (dt.datetime(2027, 11, 7, 6, 30, tzinfo=dt.timezone.utc), 'America/New_York'), (dt.datetime(2027, 3, 14, 9, 30, tzinfo=dt.timezone.utc), 'America/Denver')):
        d = now.astimezone(__import__('zoneinfo').ZoneInfo(tz)).date(); mon = d - dt.timedelta(days=d.weekday()); log = [L(str(mon + dt.timedelta(days=i))) for i in range(7)]
        p = Phone(b, site, state(log=log), now=now, tz=tz); eq(p.js("document.querySelectorAll('.wk .days .m.h').length"), 7, now); eq(p.js("document.querySelectorAll('.wk .days .t').length"), 1); assert 'Home 7 of 4' in ' '.join(p.home().split()); p.go('home'); p.set('rock-back', 0); p.tap('[data-finish]', 900); eq(p.s['log'][-1]['d'], str(d)); p.close()

@test('dates: flying to another time zone keeps the day he trained')
def _(b, site):
    p = Phone(b, site, now=ny(2026, 12, 27, 23, 30), tz='America/New_York'); p.go('a'); p.set('bridge', 0); raw = p.raw(); p.close()
    p = Phone(b, site, raw=raw, now=ny(2026, 12, 28, 12), tz='America/Los_Angeles'); eq(p.s['log'][0]['d'], '2026-12-27'); p.close()
    p = Phone(b, site, now=dt.datetime(2026, 12, 28, 5, 30, tzinfo=dt.timezone.utc), tz='America/Denver'); p.go('a'); p.set('bridge', 0); raw = p.raw(); p.close()  # 10:30 pm Sunday in Denver
    p = Phone(b, site, raw=raw, now=dt.datetime(2026, 12, 28, 17, tzinfo=dt.timezone.utc), tz='America/New_York'); eq(p.s['log'][0]['d'], '2026-12-27'); return p

# ---------------------------------------------------------------- the phone
SIZES = [(320, 568), (375, 667), (375, 812), (390, 844), (402, 874), (440, 956), (568, 320), (667, 375), (844, 390), (956, 440)]
@test('phone: nothing cut off, off the side, or too small to tap')
def _(b, site):
    out = []
    for w, h, px in [(*z, 0) for z in SIZES] + [(w, h, x) for w, h in ((320, 568), (375, 667), (390, 844), (844, 390)) for x in (20, 23, 53)]:
        if px: text_size(site, px)
        p = Phone(b, site, state(log=HIST, active=active(), text='phone' if px else ''), size=(w, h))
        for v in ('', 'home', 'a', 'b', 'progress', 'settings'):
            if v: p.go(v)
            if v in ('home', 'a', 'b'): p.js("document.querySelectorAll('.st:not(.on)').forEach(b=>b.click())"); p.wait(400)
            if v == 'a': p.tap('[data-ed="box-squat"]', 500)
            out += [f'{w}x{h} text {px} {v or "front"}: {x}' for x in p.js("""v=>{const r=document.querySelector(v?'#sheet':'#home'),o=[];if(r.scrollWidth>r.clientWidth)o.push('scrolls sideways');
              r.querySelectorAll('button,h1,h2,h3,p,b,span,small').forEach(e=>{const b=e.getBoundingClientRect();if(!b.width||e.closest('[inert] ,.pick,.th')||(e.closest('.demo,.edit')&&!e.closest('.ed .edit')))return;if(b.left<-1||b.right>innerWidth+1)o.push('off side '+e.textContent.slice(0,20));
                if(e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline'&&getComputedStyle(e).overflow!=='visible')o.push('cut '+e.textContent.slice(0,20));if(e.tagName==='BUTTON'&&(b.height<43.5||b.width<43.5))o.push('small '+(e.getAttribute('aria-label')||e.textContent)+` ${b.width}x${b.height}`)});r.querySelectorAll('.ed .stp label').forEach(e=>{const g=document.createRange();g.selectNodeContents(e);const t=g.getBoundingClientRect(),n=e.nextElementSibling.getBoundingClientRect();if(t.right>n.left&&t.bottom>n.top)o.push('under a button '+e.textContent)});return o}""", v)]
            if v: p.back()
        eq(p.errors, []); p.close()
    eq(out, [])

# The iPhone gives web apps its text size through one system font; stand in for it.
def text_size(site, px): site.edits['styles.css'] = lambda s: s + '.sys{font-size:%spx!important}' % px
SIZED = "()=>['body','.wk .hd b','.row .e','.row b','.top small','.sheetp'].map(s=>s==='.sheetp'?document.querySelector('.sec>p'):document.querySelector(s)).filter(Boolean).map(e=>parseFloat(getComputedStyle(e).fontSize))"
@test('text size: Match iPhone follows the phone, Standard puts it back')
def _(b, site):
    for motion in ('reduce', 'no-preference'):
        text_size(site, 23); p = Phone(b, site, motion=motion); p.wait(2700 if motion != 'reduce' else 0); p.go('settings'); std = p.js(SIZED); eq(std[0], 17, 'untouched until he asks')
        p.tap('[data-text-set="phone"]', 300); big = p.js(SIZED); assert all(abs(y / x - 23 / 17) < .01 for x, y in zip(std, big)), (std, big); eq(p.s['text'], 'phone'); p.open(); p.go('settings'); eq(p.js(SIZED), big, 'after reopening')
        p.js("document.head.insertAdjacentHTML('beforeend','<style>.sys{font-size:19px!important}</style>')"); p.resume(); assert abs(p.js(SIZED)[0] - 19) < .01, 'changed in iPhone Settings while away'
        p.tap('[data-text-set=""]', 300); eq(p.js(SIZED), std); eq(p.s['text'], ''); eq(p.errors, []); p.close()

@test('text size: a laptop, or a phone set smaller, never shrinks it')
def _(b, site):
    text_size(site, 13); p = Phone(b, site, state(text='phone')); eq(p.js(SIZED)[0], 17); return p

@test('phone: no box is small enough to make the iPhone zoom in')
def _(b, site):
    p = Phone(b, site); by_hand(p); p.tap('[data-paste]', 200); s = p.js("[...document.querySelectorAll('input,textarea')].map(e=>parseFloat(getComputedStyle(e).fontSize))"); p.back(); p.go('a'); s += p.js("[...document.querySelectorAll('input,textarea')].map(e=>parseFloat(getComputedStyle(e).fontSize))"); assert min(s) >= 16, s; return p

@test("phone: the keyboard's arrows cannot reach a closed weight box")
def _(b, site):
    p = Phone(b, site); p.go('a'); q = "[...document.querySelectorAll('.edit input')].filter(e=>!e.closest('[inert]')).length"; eq(p.js(q), 0); p.tap('[data-ed="box-squat"]', 500); eq(p.js(q), 2); p.g.locator('#i-box-squat-w').focus(); p.set('box-squat', 0); eq(p.js(q), 0); eq(p.js("document.activeElement.tagName"), 'BODY', 'keyboard put away'); return p

@test('phone: the keyboard never covers the box he is typing in')
def _(b, site):
    site.edits['program.js'] = lambda s: s; p = Phone(b, site, size=(390, 760)); p.go('b')
    p.js("""()=>{const v=new EventTarget();v.height=innerHeight;v.offsetTop=0;v.offsetLeft=0;v.width=innerWidth;v.scale=1;Object.defineProperty(window,'visualViewport',{configurable:true,value:v});window.__kb=h=>{v.height=innerHeight-h;v.dispatchEvent(new Event('resize'));}}""")
    p.js("document.querySelector('#sheet').scrollTop=1e5"); p.tap('[data-ed="carry"]', 500); p.g.locator('#i-carry-n').focus(); p.js('__kb(340)'); p.wait(700)
    r = p.js("[document.querySelector('#i-carry-n').getBoundingClientRect().bottom, visualViewport.height]"); assert r[0] <= r[1], r; p.js("document.activeElement.blur();__kb(0)"); p.wait(500); eq(p.js("document.querySelector('#sheet').style.paddingBottom"), ''); return p

@test('phone: swipe back closes the sheet, and then has nothing left to reopen')
def _(b, site):
    p = Phone(b, site); n = p.js('history.length'); p.go('a'); p.set('bridge', 0); p.g.go_back(); p.wait(600); eq(p.view, False, 'swipe closes'); p.go('a'); eq(p.on('bridge'), [True, False]); p.back(); eq(p.js('location.hash'), '')
    p.go('progress'); p.back(); p.go('home'); p.back(); assert p.js('history.length') <= n + 1, 'history piles up'
    p.js("history.back()") if p.js('history.state') else None; p.wait(400); eq(p.view, False, 'a second swipe reopened a day'); return p

@test('phone: closing and opening quickly keeps the day he opened')
def _(b, site):
    p = Phone(b, site); p.go('a')
    p.js("()=>{document.querySelector('[data-back]').click();document.querySelector('[data-go=\"b\"]').click()}"); p.wait(900); eq(p.view, True); assert p.g.locator('#m-carry').count() == 1; p.g.go_back(); p.wait(600); eq(p.view, False); eq(p.errors, []); return p

@test('phone: after Finish, reopening the app starts at home')
def _(b, site):
    p = Phone(b, site); p.go('home'); p.set('rock-back', 0); p.tap('[data-finish]', 900); p.g.reload(); p.wait(400); eq(p.view, False); return p

T = """(seq)=>{const s=document.querySelector('#sheet');for(const [t,pts] of seq){const e=new Event(t,{bubbles:true,cancelable:true});Object.defineProperty(e,'touches',{value:pts.map(([x,y])=>({clientX:x,clientY:y}))});(document.querySelector('.mv')||s).dispatchEvent(e)}}"""
@test('phone: pull down closes from the top; a second finger cannot leave it stuck')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.js(T, [['touchstart', [[200, 300]]], ['touchmove', [[200, 330]]], ['touchmove', [[200, 360]]], ['touchstart', [[200, 360], [100, 400]]], ['touchmove', [[200, 365], [100, 405]]], ['touchend', [[100, 405]]], ['touchend', []]]); p.wait(700)
    eq(p.view, True); eq(p.js("document.querySelector('#sheet').style.transform"), ''); eq(p.js("document.querySelector('#sheet').classList.contains('drag')"), False)
    p.js(T, [['touchstart', [[200, 300]]], ['touchmove', [[200, 330]]], ['touchmove', [[200, 480]]], ['touchend', []]]); p.wait(700); eq(p.view, False); return p

@test('phone: scrolling back up to the top does not close it', only='chrome')
def _(b, site):
    p = Phone(b, site, size=(375, 667)); p.go('home'); c = p.c.new_cdp_session(p.g)
    def swipe(y0, y1, n=12):
        c.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': 180, 'y': y0}]})
        for i in range(1, n + 1): c.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': 180, 'y': y0 + (y1 - y0) * i / n}]}); p.wait(16)
        c.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); p.wait(900)
    swipe(500, 250); a = p.js("document.querySelector('#sheet').scrollTop"); assert a > 60, a; swipe(200, 640); eq(p.view, True); eq(p.js("document.querySelector('#sheet').scrollTop"), 0); swipe(200, 560); eq(p.view, False); return p

@test('phone: a slightly wobbly tap on a set still counts', only='chrome')
def _(b, site):
    p = Phone(b, site); p.go('a'); c = p.c.new_cdp_session(p.g); r = p.js("(()=>{const r=document.querySelector('[data-set=\"bridge:0\"]').getBoundingClientRect();return [r.left+r.width/2,r.top+20]})()")
    c.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': r[0], 'y': r[1]}]})
    for d in (3, 6, 8): c.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': r[0], 'y': r[1] + d}]}); p.wait(16)
    c.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); p.wait(500); eq(p.on('bridge'), [True, False]); return p

@test('phone: opening runs, and a tap skips it')
def _(b, site):
    p = Phone(b, site, motion='no-preference'); eq(p.g.locator('.splash').count(), 1); assert until(p, lambda: p.g.locator('.splash').count() == 0, 6); eq(p.js("[...document.body.classList].join()"), ''); p.close()
    p = Phone(b, site, motion='no-preference'); p.g.mouse.click(200, 400); assert until(p, lambda: p.g.locator('.splash').count() == 0, 2.5); eq(p.errors, []); p.close()
    p = Phone(b, site, motion='reduce'); eq(p.g.locator('.splash').count(), 0); return p

# ---------------------------------------------------------------- animations
playing = "m=>{const v=document.querySelector(`#m-${m} video`);return !!v&&!v.paused&&v.currentTime>.05&&getComputedStyle(v).opacity==='1'}"
@test('clips: all ten open, loop and close')
def _(b, site):
    p = Phone(b, site, motion='no-preference'); p.wait(2700)
    for day in ('home', 'a', 'b'):
        p.go(day)
        for m in p.js("[...document.querySelectorAll('.mv')].map(m=>m.id.slice(2))"):
            p.tap(f'[data-show="{m}"]', 100); assert until(p, lambda: p.js(playing, m), 6), m
            p.js("m=>{const v=document.querySelector(`#m-${m} video`);v.currentTime=v.duration-.25;window.__end=v.duration}", m)
            assert until(p, lambda: p.js("m=>{const v=document.querySelector(`#m-${m} video`);return !v.paused&&!v.ended&&v.currentTime>.05&&v.currentTime<v.duration-.5}", m), 6), m + ' did not loop'
            p.tap(f'[data-show="{m}"]', 700); eq(p.g.locator('video').count(), 0, m); assert p.js("m=>document.querySelector(`#m-${m} .demo`).offsetHeight", m) < 2, m
        p.back()
    eq(p.errors, []); return p

@test('clips: quick taps between them leave exactly one playing')
def _(b, site):
    p = Phone(b, site, motion='no-preference'); p.wait(2700); p.go('home')
    ids = p.js("[...document.querySelectorAll('.mv')].map(m=>m.id.slice(2))")
    p.js("async ids=>{for(let i=0;i<24;i++){document.querySelector(`[data-show=\"${ids[(i*7)%4]}\"]`).click();await new Promise(r=>setTimeout(r,i%3?40:130))}}", ids); p.wait(1500)
    if p.g.locator('.mv.show').count() == 0: p.tap(f'[data-show="{ids[1]}"]', 1200)
    eq(p.g.locator('.mv.show').count(), 1); eq(p.g.locator('video').count(), 1); assert p.js("(()=>{const v=document.querySelector('.mv.show video');return v&&!v.paused})()"); eq(p.js("[...document.querySelectorAll('.demo>div')].filter(d=>d.style.overflow==='visible').length"), 0); eq(p.errors, []); return p

@test('clips: closed before it loaded, it never starts playing out of sight')
def _(b, site):
    p = Phone(b, site); p.js("()=>{window.__v=[];const c=document.createElement.bind(document);document.createElement=t=>{const e=c(t);if(t==='video')__v.push(e);return e};const f=window.fetch;window.fetch=(u,...a)=>String(u).includes('.mp4')?new Promise(r=>setTimeout(r,1500)).then(()=>f(u,...a)):f(u,...a)}")
    p.go('a'); p.tap('[data-show="bridge"]', 100); p.tap('[data-show="bridge"]', 100); p.wait(3500); eq(p.js("__v.filter(v=>!v.paused).length"), 0); return p

@test('clips: starts within the tap itself once loaded (Low Power Mode needs that)')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.wait(1800); eq(p.js("()=>{let n=0;const q=HTMLMediaElement.prototype.play;HTMLMediaElement.prototype.play=function(){n++;return q.call(this)};document.querySelector('[data-show=\"bridge\"]').click();return n}"), 1); return p

@test('clips: if the phone refuses to play, he gets the picture and a play button')
def _(b, site):
    p = Phone(b, site); p.js("()=>{HTMLMediaElement.prototype.play=function(){return Promise.reject(new DOMException('no','NotAllowedError'))}}"); p.go('a'); p.tap('[data-show="bridge"]', 1200); eq(p.js("(()=>{const v=document.querySelector('#m-bridge video');return [v.controls,v.style.opacity,document.querySelector('#m-bridge .vid img').naturalWidth>0]})()"), [True, '1', True]); eq(p.errors, []); return p

@test('clips: one that says it is playing but never moves is started over')
def _(b, site):
    p = Phone(b, site); p.js("()=>{window.__n=0;const l=HTMLMediaElement.prototype.load;HTMLMediaElement.prototype.load=function(){if(this.getAttribute('src'))__n++;return l.call(this)};const d=Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype,'currentTime');Object.defineProperty(HTMLMediaElement.prototype,'currentTime',{configurable:true,set:d.set,get(){return __n?d.get.call(this):0}})}")
    p.go('a'); p.tap('[data-show="bridge"]', 100); assert until(p, lambda: p.js(playing, 'bridge'), 6); eq(p.js('__n'), 1); p.wait(1500); eq(p.js('__n'), 1, 'and left alone after that'); return p

@test('clips: a clip stopped by locking the phone starts again when he is back')
def _(b, site):
    p = Phone(b, site); p.go('a'); p.tap('[data-show="bridge"]', 300); assert until(p, lambda: p.js(playing, 'bridge')); p.js("document.querySelector('video').pause()"); p.resume(); assert until(p, lambda: p.js(playing, 'bridge'), 3); return p

@test('clips: sixty opens leave no video behind')
def _(b, site):
    p = Phone(b, site); p.js("()=>{window.__v=[];const c=document.createElement.bind(document);document.createElement=t=>{const e=c(t);if(t==='video')__v.push(e);return e}}"); p.go('home'); ids = p.js("[...document.querySelectorAll('.mv')].map(m=>m.id.slice(2))")
    p.js("async ids=>{for(let i=0;i<60;i++){document.querySelector(`[data-show=\"${ids[i%4]}\"]`).click();await new Promise(r=>setTimeout(r,90))}}", ids); p.wait(1200); r = p.js("[__v.length, __v.filter(v=>v.getAttribute('src')).length, document.querySelectorAll('video').length]"); eq(r, [60, 1, 1]); p.back(); p.wait(600); eq(p.js("__v.filter(v=>v.getAttribute('src')).length"), 0, 'after closing the day'); return p

# ---------------------------------------------------------------- progress and long use
@test('progress: goals and charts with 0, 1 and many sessions')
def _(b, site):
    p = Phone(b, site); p.go('progress'); assert 'after its first session' in p.g.inner_text('#sheet'); p.tap('[data-goal="reach"]', 500); p.tap('[data-pick="reach:3"]', 500); eq(p.s['goals'], {'reach': 3}); assert 'Goal reached' in p.g.inner_text('[data-goal="reach"]'); p.close()
    p = Phone(b, site, state(log=HIST[:1])); p.go('progress'); assert 'First time' in p.g.inner_text('#sheet'); p.close()
    for ws in ([20] * 12, list(range(10, 130, 5)), [50, 40, 30]):
        d0 = dt.date(2026, 6, 1); p = Phone(b, site, state(log=[L(str(d0 + dt.timedelta(days=4 * i)), 'a', box_squat={'r': [8, 8], 'w': w}) for i, w in enumerate(ws)])); p.go('progress'); assert 'NaN' not in p.js("document.querySelector('#sheet').innerHTML"); t = p.g.inner_text('.lift'); assert ('Holding steady' if ws[0] == ws[-1] else 'Up 115 lb' if ws[-1] > ws[0] else 'Started at 50') in t, t; eq(p.errors, []); p.close()

def year(n=366):
    d0 = dt.date.today() - dt.timedelta(days=n); log = []
    for i in range(n):
        d = d0 + dt.timedelta(days=i); w = 15 + i // 14 * 2.5
        if d.weekday() not in (2,): log.append(L(str(d), 'home', hip_turn={'r': [5, 5]}, rock_back={'r': [8]}, counter_fold={'r': [8]}, balance={'r': [20, 25, 30]}))
        if d.weekday() == 1: log.append(L(str(d), 'a', box_squat={'r': [8, 8], 'w': w}, bridge={'r': [10, 12]}, standing_turn={'r': [5, 5]}))
        if d.weekday() == 4: log.append(L(str(d), 'b', block_deadlift={'r': [8, 8], 'w': w + 5}, split_squat={'r': [6, 6]}, carry={'r': [30, 30], 'w': w}))
    return state(log=log, goals={'walk': 1})
@test('long use: a year of history still feels instant')
def _(b, site):
    y = year(); p = Phone(b, site, y); assert len(y['log']) > 400
    t = p.js("""async()=>{const o={},T=(n,f)=>{const a=performance.now();f();document.body.offsetHeight;o[n]=Math.round((performance.now()-a)*10)/10},w=()=>new Promise(r=>setTimeout(r,700));const c=s=>document.querySelector(s).click();
      T('progress',()=>c('[data-go=progress]'));await w();T('home',()=>c('[data-back]'));await w();T('day',()=>c('[data-go=a]'));await w();T('set',()=>c('[data-set="bridge:0"]'));await w();T('finish',()=>c('[data-finish]'));return o}""")
    if A.v: print('     ', {**t, 'kb': len(p.raw()) // 1024})
    assert max(t.values()) < 100 and t['set'] < 30, t; eq(p.errors, []); return p


# ----------------------------------------------------------------
fails = 0
with sync_playwright() as pw:
    for eng in (['chrome', 'webkit'] if A.e == 'both' else [A.e]):
        b = launch(pw, eng); print(f'\n{eng} {b.version}  {ROOT}'); n = bad = 0
        for name, fn, only in TESTS:
            if A.k not in name or (only and only != eng): continue
            site = Site(ROOT); site.polite = eng == 'webkit'; n += 1
            guard = threading.Timer(600, lambda: (print('  STALLED', name, flush=True), os._exit(2))); guard.daemon = True; guard.start()
            try:
                p = fn(b, site)
                if p: assert not p.errors, p.errors; p.close()
                if A.v or not A.k == '' : print('  ok  ', name)
            except Exception as e:
                bad += 1; m = str(e).split('\nCall log')[0].strip().replace('\n', ' ')[:230] or traceback.format_exc()[-200:]; print('  FAIL', name, '|', m, flush=True)
                for c in b.contexts: c.close()
            guard.cancel(); site.close()
        fails += bad; print(f'  {n - bad} of {n} passed'); b.close()
sys.exit(1 if fails else 0)
