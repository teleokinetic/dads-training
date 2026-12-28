from moves import *
import moves
def post(s,x,z,h=1.0):
    s.cyl(WHITE,A(x,h/2,z),.022,h/2,UP,.008);s.cyl(WHITE,A(x,.012,z),.12,.012,UP,.008);s.cyl(DARK,A(x,h+.02,z),.028,.05,UP,.012)
def rod(s,m,a,b,r): s.cone(m,a,b,r,r,0)
def tower(s,x,py,face):
    s.box(WHITE,A(x,.83,0),A(.10,.83,.19),.025); s.box(DARK,A(x-face*.0,.55,0)+X*face*.095,A(.012,.36,.11),.008); s.box(WHITE,A(x,.03,0),A(.24,.03,.30),.015)
    s.cyl(DARK,A(x+face*.15,py,0),.055,.018,A(0,0,1),.008)
def machine(q):
    s=S();b=.11;P=A(mix(.0,.02,q),mix(.915,.925,q)+b,0);R=ori(31);f=Fig(P,ori(27),R,ori(12))
    an=mix(A(-.03,.53,-.105),A(-.475,.25,-.105),q);an=an+A(0,b-.02,0)+A(-.02,-.05,0)*np.sin(np.pi*q)
    s.box(WHITE,A(.12,.045,.03),A(.62,.045,.33),.02);s.box(DARK,A(.02,.10,.12),A(.20,.012,.10),.01)
    s.box(WHITE,A(.60,.62,.0),A(.055,.56,.075),.02)
    pc=f.C+R@A(.185,.0,0);s.box(DARK,pc,A(.045,.17,.135),.035,*R.T);rod(s,WHITE,pc+R@A(.04,0,0),A(.60,1.02,0),.03)
    hy=1.21
    for z in(-1,1): s.box(DARK,A(.50,hy-.055,z*.20),A(.16,.028,.05),.025);rod(s,WHITE,A(.60,1.10,0),A(.55,hy-.07,z*.20),.02);rod(s,DARK,A(.64,hy-.06,z*.20),A(.66,hy+.07,z*.20),.017)
    kn=ik(f.hip['L'],an,TH,SH,A(1,-.1,0));d=nz(an-kn);t=nz(X-d*np.dot(X,d))
    pl=an+d*.098+t*.045;s.box(DARK,pl,A(.15,.016,.075),.012,t,-d,np.cross(t,-d))
    pv=A(.42,.98,-.27);el=pl+A(0,0,-.075);rod(s,WHITE,pl+A(0,0,-.02),el+A(0,0,-.09),.018);rod(s,WHITE,el+A(0,0,-.09),pv+A(0,0,.02),.024);s.cyl(DARK,pv,.05,.035,A(0,0,1),.01);rod(s,WHITE,pv,A(.60,.98,-.02),.022)
    f.draw(s,{'L':(an,t,A(1,-.1,0),-d),'R':(A(.02,.085+b+.0,.12),X,X)},{'L':(A(.63,hy,-.20),A(-.2,-1,-.3)),'R':(A(.63,hy,.20),A(-.2,-1,.3))});return s,f.P+ori(27)@A(-.10,-.05,-.07)
def cable(q):
    s=S();P=A(0,.945,.02);p=mix(7,13,q);f=Fig(P,ori(p*.8),ori(p),ori(3))
    an=mix(A(.10,.13,-.10),A(-.42,.235,-.11),q);an[1]+=.0
    tower(s,.98,.14,-1);rod(s,DARK,A(.78,1.0,-.17),A(.78,1.24,-.17),.018);rod(s,DARK,A(.78,1.0,.17),A(.78,1.24,.17),.018)
    for z in(-.17,.17): rod(s,DARK,A(.78,1.02,z),A(.90,1.02,z),.014);rod(s,DARK,A(.78,1.22,z),A(.90,1.22,z),.014)
    kn=ik(f.hip['L'],an,TH,SH,X);d=nz(an-kn);t=nz(X-d*np.dot(X,d));cf=an-d*.035
    f.draw(s,{'L':(an,t,X,-d),'R':(A(0,.085,.10),X,X)},{'L':(A(.755,1.12,-.17),A(-.3,-1,-.4)),'R':(A(.755,1.12,.17),A(-.3,-1,.4))})
    s.cyl(DARK,cf,.052,.028,d,.012);rod(s,DARK,cf+X*.05,A(.83,.14,0),.0075);return s,f.P+ori(p)@A(-.095,-.05,-.07)
def pull(q):
    s=S();p=mix(0,57,q);P=A(mix(.02,-.24,q),mix(.915,.80,q),0);f=Fig(P,ori(p),ori(p),ori(p*.7))
    tower(s,-1.12,.42,1);h=mix(A(.17,.83,0),A(-.085,.60,0),q)+A(.05,0,0)*np.sin(np.pi*q)
    legs={k:(A(0,.085,z*.19),nz(A(1,0,z*.22)),A(1,0,z*.18)) for k,z in(('L',-1),('R',1))}
    f.draw(s,legs,{k:(h+A(0,0,z*.04),A(-1,-.2,z*.5)) for k,z in(('L',-1),('R',1))})
    pk=A(-.95,.42,0);e=h+A(-.05,-.05,0);rod(s,DARK,h+A(.03,-.05,-.045),e+A(-.04,0,0),.014);rod(s,DARK,h+A(.03,-.05,.045),e+A(-.04,0,0),.014);rod(s,DARK,e+A(-.04,0,0),pk,.0075);return s,P+ori(p)@A(-.095,-.055,.07)
def step(q):
    s=S();e=q;P=A(mix(.09,.33,e),mix(.885,1.115,e),mix(0,-.03,np.sin(np.pi*q)));p=mix(9,2,e)+7*np.sin(np.pi*q);f=Fig(P,ori(p),ori(p),ori(p*.3))
    s.box(WOOD,A(.40,.10,0),A(.24,.10,.30),.018);post(s,.72,-.42,1.16)
    up=E3(min(1,q/.75));fx=E3(max(0,min(1,(q-.18)/.82)));an=A(mix(-.10,.34,fx),mix(.10,.31,up)+.05*np.sin(np.pi*q)-.025*max(0,(q-.75)/.25),.10)
    pt=-.5*np.sin(np.pi*min(1,q*1.3)) if q<.77 else 0;t=nz(A(1,pt,0))
    f.draw(s,{'L':(A(.34,.285,-.10),X,X),'R':(an,t,X,nz(A(-pt,1,0)))},{'L':(A(.69,1.21,-.42),A(-.2,-1,-.4)),'R':(f.sho['R']+A(.05-.12*np.sin(np.pi*q),-.50,.08),A(-1,0,.4))});return s,f.hip['L']+A(-.075,.0,-.02)
N={'machine':(machine,(-60,13),A(.10,.78,0),.64,[(1.5,0,1),(.9,1,1),(1.7,1,0),(.4,0,0)]),
'cable':(cable,(-62,12),A(.22,.80,0),.66,[(1.4,0,1),(.9,1,1),(1.6,1,0),(.4,0,0)]),
'pull':(pull,(56,12),A(-.36,.78,0),.66,[(1.8,0,1),(.4,1,1),(1.3,1,0),(.9,0,0)]),
'step':(step,(-56,11),A(.22,.86,0),.66,[(1.5,0,1),(.6,1,1),(1.8,1,0),(.4,0,0)])}
def frame(k,q,sw=0,W=720,H=540):
    fn,v,l,z,_=N[k];s,g=fn(q,sw) if k=='wall' else fn(q);return render(s,v,l,z,g,W,H,ga=getattr(s,'ga',.9))
