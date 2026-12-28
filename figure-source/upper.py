from new import *
from walk import rv,D
Zs=(('L',-1),('R',1))
def seat(s,top=.43,x=0,back=None,w=.17,col=True):
    s.box(DARK,A(x,top-.035,0),A(.20,.035,w),.03)
    if col: s.box(WHITE,A(x,(top-.07)/2,0),A(.045,(top-.07)/2,.05),.012)
    if back is not None:
        R=ori(back);c=A(x,top+.10,0)+R@A(-.165,.32,0);s.box(DARK,c,A(.035,.30,.155),.03,*R.T)
def legs(f=.42,z=.13): return {k:(A(f,.085,s*z),nz(A(1,0,s*.10)),A(1,.5,s*.12)) for k,s in Zs}
def base(s,x0,x1,z=.055):
    s.box(WHITE,A((x0+x1)/2,.03,0),A((x1-x0)/2,.03,z),.012)
def col(s,x,h,z=0): s.box(WHITE,A(x,h/2,z),A(.05,h/2,.06),.015)
def foot(s,x,w=.34): s.box(WHITE,A(x,.03,0),A(.05,.03,w),.012)
def grip(s,h,ax,l=.07): s.cyl(DARK,h,.018,l,ax,.006)
def pulldown(q):
    s=S();P=A(0,.53,0);p=mix(-6,-12,q);f=Fig(P,ori(-4),ori(p),ori(mix(-10,-6,q)));seat(s)
    base(s,-.2,.70);col(s,.66,2.0);foot(s,.66);foot(s,-.2,.26);s.box(WHITE,A(.40,1.98,0),A(.31,.04,.05),.015);s.cyl(DARK,A(.14,1.93,0),.055,.018,A(0,0,1),.008)
    s.cyl(DARK,A(.27,.645,0),.05,.24,A(0,0,1),.03);rod(s,WHITE,A(.27,.66,0),A(.64,.80,0),.024)
    hy=mix(1.475,1.045,q);hx=mix(.10,.165,q);b=A(hx,hy+.03,0)
    s.cyl(DARK,b,.016,.27,A(0,0,1),.006)
    for z in(-1,1): rod(s,DARK,b+A(0,0,z*.265),A(hx,hy-.035,z*.47),.016)
    rod(s,DARK,b,A(.14,1.93,0),.007)
    f.draw(s,legs(),{k:(A(hx,hy+.012,z*.335),A(-.25,-1,z*.45)) for k,z in Zs});return s,f.C+A(-.075,.0,.09)
def row(q,hi=False):
    s=S();P=A(0,.53,0);f=Fig(P,ori(3),ori(mix(6,2,q)),ori(0));seat(s);base(s,-.12,.86);foot(s,-.12,.24);foot(s,.82)
    h=2.0 if hi else 1.5;col(s,.82,h);cp=f.C+A(.165,.02,0);s.box(DARK,cp,A(.035,.13,.12),.03);rod(s,WHITE,cp+A(.03,0,0),A(.80,cp[1],0),.026)
    a,b=(A(.47,1.385,.22),A(.10,1.02,.29)) if hi else (A(.50,.83,.20),A(.045,.80,.215)); c=mix(a,b,q);c=c+(A(.035,.0,0) if hi else A(0,-.035,0))*np.sin(np.pi*q)
    pv=A(.80,1.93,.17) if hi else A(.80,1.42,.17)
    s.box(WHITE,A(.80,pv[1],0),A(.05,.045,.20),.015);arms={}
    for k,z in Zs:
        g=c*A(1,1,z);ax=nz(A(.25,1,0)) if not hi else nz(A(.5,1,0));grip(s,g,ax);e=g+ax*.085+A(.03,0,z*.012);rod(s,DARK,g+ax*.07,e,.014);rod(s,WHITE,e,pv*A(1,1,z),.017);s.cyl(DARK,pv*A(1,1,z)+A(0,0,z*.02),.04,.02,A(0,0,1),.008)
        arms[k]=(g,A(-1,-.75,z*.12) if not hi else A(-.2,-1,z*.45))
    f.draw(s,legs(.40),arms);return s,f.C+A(-.105,.05,.05)
def highrow(q): return row(q,True)
def incline(q):
    s=S();a=-48;P=A(0,.525,0);f=Fig(P,ori(a+4),ori(a),ori(a+16));seat(s,.42,.02);R=ori(a)
    c=f.W+R@A(-.155,.17,0);s.box(DARK,c,A(.035,.37,.145),.03,*R.T);rod(s,WHITE,c+R@A(-.05,.1,0),A(-.36,.05,0),.032);base(s,-.52,.16);foot(s,-.50,.24);foot(s,.14,.22);arms={}
    for k,z in Zs:
        sh=f.sho[k];h=mix(sh+A(.10,.075,z*.155),sh+A(.095,.515,z*.055),q);h[2]+=z*.05*np.sin(np.pi*q);dumb(s,h,A(0,0,1),.062,.125);arms[k]=(h+A(0,-.03,0),A(.05,-1,z*.75))
    f.draw(s,legs(.44,.16),arms);return s,f.C+R@A(.10,.09,.05)
def press(q):
    s=S();P=A(0,.53,0);f=Fig(P,ori(-5),ori(-6),ori(-1));seat(s,back=-6);base(s,-.42,.2);foot(s,-.40);foot(s,.18,.24);col(s,-.36,1.78);s.box(WHITE,A(-.22,1.74,0),A(.16,.045,.37),.015);arms={}
    c=mix(A(.235,.93,.285),A(.545,.965,.215),q);c=c+A(0,-.02,0)*np.sin(np.pi*q)
    for k,z in Zs:
        g=c*A(1,1,z);pv=A(-.10,1.72,z*.36);grip(s,g,A(0,0,1),.075);e=g+A(.0,.0,z*.085);rod(s,WHITE,e,A(e[0]-.02,1.32,z*.36),.018);rod(s,WHITE,A(e[0]-.02,1.32,z*.36),pv,.018);s.cyl(DARK,pv,.042,.022,A(0,0,1),.008);arms[k]=(g+A(-.015,0,0),A(-.35,-.75,z*.8))
    f.draw(s,legs(.42),arms);return s,f.C+A(.10,.08,.04)
def crunch(q):
    s=S();P=A(0,.53,0);f=Fig(P,ori(mix(-4,8,q)),ori(mix(0,43,q)),ori(mix(-2,40,q)));seat(s);Rb=ori(-4);s.box(DARK,P+A(-.16,.08,0),A(.035,.13,.14),.03);base(s,-.32,.30);foot(s,-.30,.30);foot(s,.28,.24);col(s,-.28,.86);rod(s,WHITE,A(-.26,.62,0),A(-.17,.61,0),.03)
    R=ori(mix(0,43,q));r=f.W+R@A(.165,.25,0);s.cyl(DARK,r,.055,.17,A(0,0,1),.03)
    pv=A(-.02,.66,.25);
    for z in(-1,1): rod(s,WHITE,r+A(0,0,z*.16),r+A(0,0,z*.25),.016);rod(s,WHITE,r+A(0,0,z*.25),pv*A(1,1,z),.019);s.cyl(DARK,pv*A(1,1,z),.045,.022,A(0,0,1),.008);rod(s,WHITE,pv*A(1,1,z),A(-.28,.66,z*.02),.018)
    s.cyl(DARK,A(.50,.20,0),.045,.20,A(0,0,1),.03);rod(s,WHITE,A(.50,.18,0),A(.28,.03,0),.022)
    arms={k:(r+R@A(.035,.045,0)+A(0,0,z*.115),A(.25,-1,z*.9)) for k,z in Zs}
    f.draw(s,legs(.40),arms);return s,f.W+ori(mix(-4,30,q))@A(.095,.03,.03)
def pushdown(q):
    s=S();P=A(0,.53,0);f=Fig(P,ori(2),ori(mix(2,5,q)),ori(mix(1,3,q)));seat(s,back=-3);base(s,-.46,.2);foot(s,-.44,.36);foot(s,.18,.24);col(s,-.40,1.0);s.box(WHITE,A(-.40,.70,0),A(.05,.045,.36),.015);rod(s,WHITE,A(-.40,.86,0),A(-.19,.86,0),.026);arms={}
    c=mix(A(.175,.845,.285),A(.09,.468,.285),q)+A(.03,0,0)*np.sin(np.pi*q)
    for k,z in Zs:
        g=c*A(1,1,z);pv=A(-.40,.70,z*.355);ax=nz(A(1,mix(.18,-.10,q),0));grip(s,g,ax,.075);e=g-ax*.075+A(0,0,z*.03);rod(s,DARK,g-ax*.07,e,.016);rod(s,WHITE,e,A(-.14,(e[1]+pv[1])/2+mix(.03,-.02,q),z*.355),.019);rod(s,WHITE,A(-.14,(e[1]+pv[1])/2+mix(.03,-.02,q),z*.355),pv,.019);s.cyl(DARK,pv+A(0,0,z*.02),.045,.022,A(0,0,1),.008);arms[k]=(g+A(0,.012,0),A(-1,-.15,z*.18))
    f.draw(s,legs(.42),arms);return s,f.sho['R']+A(-.075,-.14,.03)
def curl(q):
    s=S();P=A(-.02,.55,0);f=Fig(P,ori(8),ori(14),ori(12));seat(s,.45,-.02);base(s,-.14,.62);foot(s,-.14,.24);foot(s,.60);u=np.radians(-46);ud=A(np.cos(u),np.sin(u),0);arms={}
    pc=f.SH+ud*.225+A(-np.sin(u),np.cos(u),0)*-.095;R=np.column_stack([ud,A(-np.sin(u),np.cos(u),0),A(0,0,1)]);s.box(DARK,pc,A(.15,.033,.26),.028,*R.T);rod(s,WHITE,pc-R[:,1]*.03,A(.42,.06,0),.035)
    th=np.radians(mix(-34,112,q));eL=f.sho['R']+ud*UA;pv=A(eL[0],eL[1],.33);g=eL+A(np.cos(th),np.sin(th),0)*.262
    s.cyl(DARK,A(g[0],g[1],0)+A(np.cos(th),np.sin(th),0)*.03,.016,.31,A(0,0,1),.006)
    for z in(-1,1): e=A(g[0],g[1],z*.31)+A(np.cos(th),np.sin(th),0)*.03;rod(s,WHITE,e,pv*A(1,1,z),.017);s.cyl(DARK,pv*A(1,1,z),.045,.022,A(0,0,1),.008);rod(s,WHITE,pv*A(1,1,z)+A(0,-.0,z*.01),A(.60,.05,z*.30),.018)
    for k,z in Zs: arms[k]=(A(g[0],g[1],f.sho[k][2]),A(.55,-1,0))
    f.draw(s,legs(.36),arms);return s,f.sho['R']+ud*.15+A(.02,.045,.01)
def calf(q):
    s=S();a=-D(34)*q;b=np.array([.13,.025]);an=b+rv(a,-.13,.060);P=A(.012+.03*q,.948+(an[1]-.085),-.075);f=Fig(P,ori(0),ori(-1),ori(-4*q))
    post(s,.40,-.40,1.02);t=A(np.cos(a),np.sin(a),0);h=f.hip['R'];kn=h+A(.428,.02,.0);ra=kn+A(-.0,-.42,0)
    f.draw(s,{'L':(A(an[0],an[1],-.09),t,X,A(-np.sin(a),np.cos(a),0)),'R':(ra,X,A(1,.6,0))},{'L':(A(.37,1.075,-.40),A(-.3,-1,-.4)),'R':(f.sho['R']+A(.05,mix(.50,.536,q),.015),A(-.4,0,1))})
    k=f.knL;return s,k+(A(an[0],an[1],-.09)-k)*.35+A(-.045,0,.0)
N={'pulldown':(pulldown,(112,10),A(.16,.98,0),.80,[(1.3,0,1),(.5,1,1),(1.9,1,0),(.5,0,0)]),
'lowrow':(row,(112,12),A(.28,.78,0),.63,[(1.2,0,1),(.7,1,1),(1.8,1,0),(.4,0,0)]),
'highrow':(highrow,(112,10),A(.24,.98,0),.80,[(1.3,0,1),(.6,1,1),(1.8,1,0),(.5,0,0)]),
'incline':(incline,(52,14),A(-.06,.74,0),.55,[(1.3,0,1),(.4,1,1),(1.9,1,0),(.4,0,0)]),
'press':(press,(46,12),A(.0,.90,0),.76,[(1.3,0,1),(.4,1,1),(1.9,1,0),(.4,0,0)]),
'crunch':(crunch,(58,12),A(.06,.66,0),.53,[(1.4,0,1),(.7,1,1),(1.9,1,0),(.4,0,0)]),
'pushdown':(pushdown,(60,12),A(.0,.70,0),.58,[(1.2,0,1),(.6,1,1),(1.8,1,0),(.4,0,0)]),
'curl':(curl,(56,14),A(.16,.70,0),.54,[(1.2,0,1),(.5,1,1),(1.8,1,0),(.4,0,0)]),
'calf':(calf,(60,8),A(.13,.98,-.05),.80,[(1.3,0,1),(1.0,1,1),(1.9,1,0),(.5,0,0)])}
def frame(k,q,sw=0,W=720,H=540):
    fn,v,l,z,_=N[k];s,g=fn(q);return render(s,v,l,z,g,W,H,ga=.9,gr=getattr(s,'gr',.12))
if __name__=='__main__':
    import cv2
    r=[np.hstack([frame(k,q,W=360,H=270) for q in(0,.5,1)]) for k in N]
    r.append(r[0]*0);cv2.imwrite('up.png',np.hstack([np.vstack(r[:5]),np.vstack(r[5:])])[:,:,::-1])
