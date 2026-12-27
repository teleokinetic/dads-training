from fig import *
E3=lambda x:x*x*(3-2*x)
mix=lambda a,b,t:a+(b-a)*t
X=A(1,0,0)
# every move: pose(t in 0..1) -> scene, plus camera; tl = [(seconds, from, to)...]
def turn(q):
    s=S();R=np.column_stack([UP,-X,A(0,0,1)]);P=A(0,.125,0);f=Fig(P,R,R,R@rot(A(0,0,1),0));f.H=f.H+A(0,.0,0)
    a=np.radians(mix(-4,34,q));kn=f.hip['L']+UP*TH;sh=A(np.cos(a),.02,-np.sin(a));an=kn+sh*SH
    s.cone(WHITE,A(-1,-.02,0),A(.9,-.02,0),.001,.001)
    f.draw(s,{'L':(an,nz(UP+sh*.12),UP*1.0+X*-.3,nz(-sh+UP*.12)),'R':(A(.42,.085,.11),X,UP+A(0,0,.15))},{'L':(A(-.02,.05,-.36),A(0,.1,-1)),'R':(A(-.02,.05,.36),A(0,.1,1))})
    return s,f.hip['L']+A(.02,.10,-.02)
def circ(c1,r1,c2,r2,up):
    d=c2-c1;L=np.linalg.norm(d);x=(r1*r1-r2*r2+L*L)/(2*L);h=np.sqrt(max(r1*r1-x*x,0));u=d/L;n=nz(up-u*np.dot(up,u));return c1+u*x+n*h
def rock(q):
    s=S();t=np.radians(mix(2,62,q));K=A(0,.055,0);hp=K+TH*A(-np.sin(t),np.cos(t),0);hand=A(.52,.03,0)
    P=hp+A(0,.03,0);sh=circ(P,.46,hand,.50,UP);u=nz(sh-P);p=np.degrees(np.arctan2(u[0],u[1]));R=ori(p);f=Fig(P,R,R,ori(p-14))
    legs={};arms={}
    for k,z in(('L',-1),('R',1)):
        f.hip[k]=A(hp[0],hp[1],z*.095);legs[k]=(A(-.41,.075,z*.10),nz(A(-1,-.25,0)),A(1,-.6,0),nz(A(-.25,1,0))*-1);arms[k]=(A(.52,.045,z*.18),A(-.6,.1,z*.5))
    f.draw(s,legs,arms);return s,P+A(-.05,.03,0)
def fold(q):
    s=S();p=mix(40,84,q);P=A(mix(-.03,-.25,q),mix(.90,.845,q),0);R=ori(p);f=Fig(P,ori(p-6),R,ori(p-8))
    for z in(0,): s.box(WHITE,A(1.00,.44,0),A(.24,.44,.42),.02);s.box(WOOD,A(.985,.895,0),A(.275,.02,.45),.012)
    f.draw(s,{'L':(A(0,.085,-.11),X,X),'R':(A(0,.085,.11),X,X)},{'L':(A(.80,.945,-.17),A(0,-1,-.4)),'R':(A(.80,.945,.17),A(0,-1,.4))});return s,f.hip['R']+A(-.10,-.22,.02)
def bal(q,sw=0):
    s=S();P=A(0,.925,mix(0,-.085,min(1,q*1.6))+sw*.008);R=ori(1,0,sw*1.2);f=Fig(P,R,ori(0,0,-sw*1.5),ori(0,0,0))
    e=E3(q);an=mix(A(0,.085,.10),A(.02,.50,.12),e)
    s.box(WHITE,A(.02,.44,-.82),A(.22,.44,.20),.02);s.box(WOOD,A(.02,.895,-.82),A(.25,.02,.23),.012)
    f.draw(s,{'L':(A(0,.085,-.10),nz(A(1,0,-.12)),X),'R':(an,nz(A(1,-.35*e,.05)),nz(A(1,.3,.1)))},{'L':(A(.10,.94,-.64+sw*.0),A(-.5,-.4,-1)),'R':(A(.05,.86+sw*.01,.36),A(-1,0,.4))});return s,f.hip['L']+A(.0,-.02,-.075)
def box(q):
    s=S();P=A(mix(0,-.36,q),mix(.93,.555,q**.92),0);p=mix(2,33,E3(q));f=Fig(P,ori(p),ori(p-3),ori(p*.35))
    s.box(WOOD,A(-.45,.215,0),A(.20,.215,.25),.02)
    ch=f.SH+ori(p-3)@A(.215,-.125,0)
    legs={k:(A(0,.085,z*.155),nz(A(1,0,z*.32)),nz(A(1,.1,z*.42))) for k,z in(('L',-1),('R',1))}
    arms={k:(ch+A(-.01,-.015,z*.052),A(-.1,-1,z*.55)) for k,z in(('L',-1),('R',1))}
    f.draw(s,legs,arms);dumb(s,ch+A(.012,-.04,0),ori(p-3)[:,1],.07,.115);return s,f.hip['R']+(f.knR-f.hip['R'])*.55+UP*.07
def bridge(q):
    s=S();e=q;S0=A(-.46,.12,0);py=mix(.125,.375,e);px=-.46+np.sqrt(.46**2-(py-.12)**2);P=A(px,py,0);u=nz(S0-P);fw=nz(UP-u*np.dot(UP,u));R=np.column_stack([fw,u,np.cross(fw,u)])
    Rh=np.column_stack([UP,-X,A(0,0,1)]);f=Fig(P,R,R,Rh);f.H=A(-.70,.125,0)
    f.draw(s,{'L':(A(.44,.085,-.11),X,UP+X*.3),'R':(A(.44,.085,.11),X,UP+X*.3)},{'L':(A(-.02,.045,-.30),A(0,.1,-1)),'R':(A(-.02,.045,.30),A(0,.1,1))});return s,P+R@A(-.09,-.05,.06)
def pivot(q):
    s=S();y=mix(-6,44,q);L0=A(0,.085,-.10);R=ori(2,y);P=L0+A(0,.838,0)+ori(0,y)@A(0,0,.085);f=Fig(P,R,ori(2,y),ori(0,y))
    ra=P+ori(0,y)@A(-.12,0,.15);ra[1]=.135
    s.cyl(WHITE,A(.52,.50,-.42),.022,.50,UP,.008);s.cyl(WHITE,A(.52,.012,-.42),.12,.012,UP,.008);s.cyl(DARK,A(.52,1.02,-.42),.028,.05,UP,.012)
    fd=ori(0,y)[:,0]
    f.draw(s,{'L':(L0,X,X),'R':(ra,nz(fd+UP*-.55),fd,nz(UP+fd*.55))},{'L':(A(.50,1.05,-.42),A(-.2,-1,-.5)),'R':(f.sho['R']+ori(0,y)@A(.03,-.50,.10),A(-1,0,.4))});return s,f.hip['L']+ori(0,y)@A(.085,.0,-.01)
def hinge(q):
    s=S();p=mix(1,64,q);P=A(mix(0,-.27,q),mix(.925,.79,q),0);f=Fig(P,ori(p),ori(p),ori(p*.72));legs={};arms={}
    for k,z in(('L',-1),('R',1)):
        s.box(WOOD,A(.10,.165,z*.36),A(.17,.165,.13),.018)
        h=f.sho[k]+A(0,-.535,0);h[2]=z*mix(.27,.33,q);h[0]=mix(f.sho[k][0]+.02,.10,q);h[1]=max(h[1],.445);legs[k]=(A(0,.085,z*.115),nz(A(1,0,z*.1)),X);arms[k]=(h,A(-1,0,z*.3));dumb(s,h+A(0,-.05,0),X,.058,.13)
    f.draw(s,legs,arms);return s,P+ori(p)@A(-.09,-.06,.07)
def split(q):
    s=S();P=A(mix(.02,.03,q),mix(.815,.565,q),0);f=Fig(P,ori(4),ori(mix(5,11,q)),ori(3))
    s.cyl(WHITE,A(.62,.50,-.40),.022,.50,UP,.008);s.cyl(WHITE,A(.62,.012,-.40),.12,.012,UP,.008);s.cyl(DARK,A(.62,1.02,-.40),.028,.05,UP,.012)
    f.draw(s,{'L':(A(.33,.085,-.10),X,X+UP*.2),'R':(A(-.50,.155,.10),nz(A(1,-1.15,0)),nz(A(.8,-.75,0)),nz(A(1.15,1,0)))},{'L':(A(.59,1.05,-.40),A(-.2,-1,-.4)),'R':(P+A(.04,.0,.30),A(-1,.1,.5))});return s,f.hip['L']+(f.knL-f.hip['L'])*.45+A(.0,.07,-.02)
def carry(q):
    s=S();ph=2*np.pi*q;P=A(0,.915+.012*np.cos(2*ph),.012*np.sin(ph));yw=5*np.sin(ph);f=Fig(P,ori(2,yw),ori(2,-yw),ori(0,0));legs={}
    for k,z,o in(('L',-1,0),('R',1,.5)):
        u=(q+o)%1
        if u<.6: x=mix(.31,-.31,u/.6);y=.085+max(0,(u-.45)/.15)**2*.07;pt=mix(0,-.8,max(0,(u-.45)/.15)) if u>.45 else mix(.30,0,min(1,u/.1))
        else: w=(u-.6)/.4;x=mix(-.31,.31,E3(w));y=.085+.07*(1-w)**2+.085*np.sin(np.pi*w);pt=mix(-.8,.30,w)
        t=nz(A(1,pt,0));legs[k]=(A(x,y,z*.085),t,X,nz(A(-pt,1,0)))
    sw=np.sin(ph+np.pi/2);hR=f.sho['R']+A(.02+.02*sw,-.54,.07)
    f.draw(s,legs,{'R':(hR,A(-1,0,.2)),'L':(f.sho['L']+A(-.17*sw*-1,-.49+.04*abs(sw),-.06),A(-1,-.1,-.3))});dumb(s,hR+A(0,-.05,0),X,.07,.13);s.stripe=q*2*.62;return s,f.W+A(.02,-.01,-.12)
M={ # name:(fn, (cam yaw, pitch), look, zoom, timeline)
'turn':(turn,(-14,56),A(-.03,.16,-.03),.40,[(1.3,0,1),(1.5,1,1),(1.3,1,0),(.5,0,0)]),
'rock':(rock,(66,13),A(.0,.30,0),.32,[(1.7,0,1),(.9,1,1),(1.5,1,0),(.4,0,0)]),
'fold':(fold,(66,12),A(.36,.70,0),.52,[(1.8,0,1),(1.0,1,1),(1.6,1,0),(.4,0,0)]),
'bal':(bal,(18,8),A(0,.84,-.24),.60,[(1.0,0,1),(3.2,1,1),(1.0,1,0),(.5,0,0)]),
'box':(box,(52,11),A(-.14,.80,0),.58,[(2.6,0,1),(.4,1,1),(1.2,1,0),(.5,0,0)]),
'bridge':(bridge,(64,13),A(-.12,.24,0),.31,[(1.1,0,1),(1.8,1,1),(1.3,1,0),(.4,0,0)]),
'pivot':(pivot,(10,27),A(.12,.80,-.14),.62,[(1.6,0,1),(.8,1,1),(1.6,1,0),(.5,0,0)]),
'hinge':(hinge,(58,11),A(-.02,.80,0),.58,[(1.9,0,1),(.4,1,1),(1.3,1,0),(.6,0,0)]),
'split':(split,(-58,10),A(.02,.76,0),.58,[(1.7,0,1),(.4,1,1),(1.3,1,0),(.5,0,0)]),
'carry':(carry,(46,11),A(0,.80,0),.60,[(1.3,0,1)]),
}
def frame(k,q,sw=0,W=720,H=540):
    fn,v,l,z,_=M[k];s,g=fn(q,sw) if k=='bal' else fn(q);return render(s,v,l,z,g,W,H,stripe=getattr(s,'stripe',-99))
