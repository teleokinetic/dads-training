# The first checks: python3 tests/check.py. The rest are in reliability.py.
# logic: carry-forward, un-tap, auto-save, alternation, discard, backup, old day filing
from playwright.sync_api import sync_playwright
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Site, launch, REPO
fails = 0
with sync_playwright() as p:
  for engine in ('chrome', 'webkit'):
    print(engine)
    site=Site(REPO); b=launch(p,engine); c=b.new_context(viewport={"width":375,"height":667},has_touch=True,is_mobile=True,service_workers="block",reduced_motion="reduce"); g=c.new_page(); er=[]; g.on("pageerror",lambda e:er.append(str(e)))
    U=site.url+"index.html"; g.goto(U); g.wait_for_timeout(300)
    st=lambda:json.loads(g.evaluate("localStorage.getItem('dad-state-v1')||'{}'")); 
    def ok(n,v):
        global fails; fails+=not v; print('ok ' if v else 'FAIL',n)
    ok('no sample button when live',g.locator('[data-sample]').count()==0)
    g.tap('.hero'); g.wait_for_timeout(200); g.tap('[data-ed=box-squat]'); g.fill('#i-box-squat-w','12.5'); g.tap('[data-step="box-squat:n:-1"]')
    g.wait_for_timeout(100); g.tap('[data-set="box-squat:0"]'); ok('edited values logged',st()['active']['moves']['box-squat']=={'w':12.5,'n':7,'r':[7,None]})
    g.tap('[data-ed=box-squat]'); g.tap('[data-step="box-squat:n:-1"]'); a=st()['active']['moves']['box-squat']; ok('next set changes, first stays',a['r']==[7,None] and a['n']==6)
    [(g.tap('[data-set="box-squat:1"]'),g.wait_for_timeout(450)) for _ in range(3)]; ok('untap and retap',st()['active']['moves']['box-squat']['r']==[7,6])
    g.tap('[data-back]'); g.wait_for_timeout(100); ok('home says continue','Continue' in g.inner_text('.hero'))
    g.reload(); g.wait_for_timeout(300); ok('survives reload','Continue' in g.inner_text('.hero')); g.tap('.hero'); g.wait_for_timeout(150); ok('sets still ticked',g.locator('.st.on').count()==2)
    g.tap('[data-finish]'); g.wait_for_timeout(800); g.tap('.fin button'); g.wait_for_timeout(200); s=st(); ok('unticked moves left out',list(s['log'][0]['moves'])==['box-squat'] and s['active'] is None); ok('next is day B','Day B' in g.inner_text('.hero'))
    # two days ago, left open
    g.evaluate("""()=>{const s=JSON.parse(localStorage.getItem('dad-state-v1'));s.active={day:'b',last:Date.now()-2*864e5,moves:{'block-deadlift':{w:20,n:8,r:[8,8]},'split-squat':{n:6,r:[null,null]},'carry':{w:null,n:30,r:[null,null]}}};localStorage.setItem('dad-state-v1',JSON.stringify(s))}"""); g.reload(); g.wait_for_timeout(300); s=st(); ok('old session filed under its day',len(s['log'])==2 and s['log'][0]['day']=='b' and s['log'][0]['d']<s['log'][1]['d'])
    g.tap('[data-go=a]') if g.locator('.row[data-go=a]').count() else g.tap('.hero'); g.wait_for_timeout(200)
    k=g.evaluate("location.hash"); g.evaluate("document.querySelector('[data-drop]').click()"); g.wait_for_timeout(150); ok('discard empty closes '+k,not g.evaluate("document.body.classList.contains('open')"))
    g.evaluate("document.querySelector('[data-go=a]').click()"); g.wait_for_timeout(200); ok('starts from last time',g.inner_text('[data-set="box-squat:0"] span')=='7' and '12.5' in g.inner_text('.val >> nth=0'))
    g.tap('[data-back]'); g.wait_for_timeout(100); g.tap('[data-go=progress]'); g.wait_for_timeout(200); g.tap('[data-goal=reach]'); g.wait_for_timeout(100); g.tap('[data-pick="reach:2"]'); g.wait_for_timeout(400); ok('goal saved',st()['goals']['reach']==2 and 'Mid-shin' in g.inner_text('[data-goal=reach]'))
    ok('no sideways scroll',g.evaluate("document.querySelector('#sheet').scrollWidth<=innerWidth"))
    g.tap('[data-back]'); g.wait_for_timeout(100); g.tap('[data-go=settings]'); g.wait_for_timeout(150); bk=json.dumps(st()); g.tap('#backup summary'); g.tap('[data-paste]'); g.fill('#bk','nope'); g.tap('[data-restore]'); ok('bad backup refused',len(st()['log'])==2); g.fill('#bk',bk); g.tap('[data-restore]'); g.wait_for_timeout(200); ok('backup restores',len(st()['log'])==2)
    ok('no errors '+str(er),not er)
    for w,h in((320,568),(844,390),(1280,800)):
        g.set_viewport_size({"width":w,"height":h}); g.wait_for_timeout(200); g.screenshot(path=f'w{w}.png'); print(w,g.evaluate("document.querySelector('#home').scrollWidth"))
        g.evaluate("document.querySelector('[data-go=home]').click()"); g.wait_for_timeout(300); g.screenshot(path=f'w{w}b.png'); print(' ',g.evaluate("document.querySelector('#sheet').scrollWidth-document.querySelector('#sheet').clientWidth")); g.evaluate("document.querySelector('[data-back]').click()"); g.wait_for_timeout(100)
    b.close()
    site.close()
sys.exit(1 if fails else 0)
