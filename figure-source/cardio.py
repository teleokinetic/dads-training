# The four cardio machines. Each is one endless cycle, q in 0..1, played at an even speed.
from upper import *
import walk
from walk import herm
def lerp(a,b,t): return a+(b-a)*t
def meet(c1,r1,c2,r2,side):   # where two circles in the x-y plane cross
    d=c2-c1;L=np.linalg.norm(d);x=(r1*r1-r2*r2+L*L)/(2*L);h=np.sqrt(max(r1*r1-x*x,0));u=d/L;return c1+u*x+A(-u[1],u[0],0)*h*side
def tilt(a): return A(np.cos(a),np.sin(a),0),A(-np.sin(a),np.cos(a),0)
def console(s,c,p=-32,w=.17):
    R=ori(p);s.box(DARK,c,A(.028,.105,w),.025,*R.T);s.box(ACC,c+R@A(-.030,.045,0),A(.004,.012,w*.55),.003,*R.T)
def tread(q):
    s=S();b=.17;ph=2*np.pi*q;m=2*np.pi*(q-.05);Vv=walk.V
    P=A(-.02,.939+b-.013*np.cos(2*m),-.014*np.sin(m));yw=-5*np.cos(ph);f=Fig(P,ori(2,yw),ori(4,-yw*.8),ori(1,0));lg={}
    for k,z,o in(('L',-1,0),('R',1,.5)):
        x,y,a=walk.foot(q+o);t,u=tilt(a);lg[k]=(A(x-.02,y+b,z*.075),t,X,u)
    # deck: the belt's marks slide back exactly as fast as the standing foot, and vanish under the end caps
    s.box(DARK,A(-.04,b-.035,0),A(.80,.035,.235),.012);n=6;d=Vv/n
    for i in range(-3,5):
        x=-.02+(i-(q*n)%1)*d
        if -.74<x<.70: s.box(WOOD,A(x,b-.004,0),A(.007,.0065,.215),.003)
    for z in(-1,1): s.box(WHITE,A(-.02,b-.045,z*.285),A(.84,.052,.052),.025)
    s.box(WHITE,A(-.83,b-.05,0),A(.045,.052,.30),.03);s.box(WHITE,A(.84,b-.02,0),A(.17,.10,.335),.05)
    for z in(-1,1):
        rod(s,WHITE,A(.82,b,z*.33),A(.70,1.22,z*.33),.028);rod(s,DARK,A(.70,1.17,z*.33),A(.47,1.145,z*.33),.021)
    rod(s,WHITE,A(.70,1.22,-.33),A(.70,1.22,.33),.026);console(s,A(.70,1.31,0),-28,.20);c=np.cos(ph);ar={}
    for k,z,g in(('R',1,1),('L',-1,-1)):
        w=g*c;ar[k]=(f.sho[k]+A(.20*w+.055,-.485+.055*w+.02*w*w,-z*.0),A(-1,-.12,z*.35))
    f.draw(s,lg,ar);return s,f.C+f.Rc@A(.10,.05,-.03)
RISE,RUN=.20,.25;LAND=(.235,.60);ST=.60
SW=[.08,.60,.11,.85,.5]   # how the foot swings up past the next step
def climb(q):
    s=S();y0=lambda x:LAND[1]+(x-LAND[0])*RISE/RUN        # height of a tread centred at x
    for i in range(-5,5):
        x=LAND[0]+(i-(2*q)%1)*RUN;y=y0(x)
        if y<-.02 or x>.74: continue
        h=(y+.06)/2;s.box(DARK,A(x+.012,y-h,0),A(RUN/2+.008,h,.27),.012);s.box(WOOD,A(x-RUN/2+.012,y-.012,0),A(.014,.0135,.262),.006)
    an=np.arctan2(RISE,RUN);u,v=tilt(an);R=np.column_stack([u,v,A(0,0,1)])
    for z in(-1,1): s.box(WHITE,A(.135,y0(.135)-.29,z*.315),A(.72,.085,.04),.03,*R.T)
    s.box(WHITE,A(.76,.53,0),A(.15,.53,.355),.05);s.box(WHITE,A(-.47,.045,0),A(.17,.045,.355),.03)
    lg={}
    def stand(w):   # w: share of the cycle since landing. Whole foot down, then the heel peels up late
        x=LAND[0]-2*RUN*w;y=y0(x);a=-D(34)*max(0,(w-.40)/(ST-.40))**1.6;bl=np.array([x+.065,y+.025]);r=bl+rv(a,-.13,.060);return r[0],r[1],a
    e=1e-3;vel=lambda w:[(p-o)/e for p,o in zip(stand(w),stand(w-e))]
    for k,z,o in(('L',-1,0),('R',1,.5)):
        w=(q+o)%1
        if w<=ST: x,y,a=stand(w)
        else:
            t=(w-ST)/(1-ST);p0,p1=stand(ST),stand(0);T=1-ST;v0=vel(ST);v1=[(b-c)/e for b,c in zip(stand(e),stand(0))]
            x=herm(p0[0],p1[0],v0[0]*T*.5,v1[0]*T*.6,t)-SW[0]*np.sin(np.pi*t**SW[3])**2;y=herm(p0[1],p1[1],SW[1],v1[1]*T*1.0,t)+SW[2]*np.sin(np.pi*t**SW[3])**2;a=herm(p0[2],p1[2],-.1,0,min(1,t/SW[4])) if t<SW[4] else p1[2]
        t,u=tilt(a);lg[k]=(A(x,y,z*.09),t,A(1,.2,z*.06),u)
    ph=2*np.pi*q
    P=A(-.02,1.372+.012*np.cos(2*(ph-1.0)),-.022*np.sin(ph+.2));f=Fig(P,ori(6,-4*np.cos(ph),1.5*np.sin(ph)),ori(8,3*np.cos(ph)),ori(4));ar={}
    for k,z in Zs:
        rod(s,WHITE,A(.72,.95,z*.33),A(.66,1.62,z*.33),.027);rod(s,DARK,A(.67,1.545,z*.33),A(.16,1.43,z*.33),.021);rod(s,WHITE,A(.17,1.43,z*.33),A(.40,.80,z*.33),.021)
        ar[k]=(A(.255,1.478,z*.325),A(-1,-.35,z*.5))
    rod(s,WHITE,A(.66,1.62,-.33),A(.66,1.62,.33),.026);console(s,A(.66,1.72,0),-24,.19)
    f.draw(s,lg,ar);s.lg=lg;s.f=f;return s,f.C+f.Rc@A(.10,.05,-.03)
def bike(q):
    s=S();C=A(.02,.335,0);r=.165;ph=-2*np.pi*q;P=A(-.215,1.112,0);sw=np.sin(ph)
    f=Fig(P,ori(17,0,1.2*sw),ori(25,0,-1.0*sw),ori(9));lg={};ar={}
    s.box(WHITE,A(0,.035,0),A(.66,.035,.05),.015);foot(s,-.62,.27);foot(s,.62,.27)
    s.cyl(WHITE,A(.16,.345,0),.265,.048,A(0,0,1),.03);s.cyl(DARK,A(.16,.345,0),.185,.053,A(0,0,1),.01);s.cyl(DARK,C,.045,.085,A(0,0,1),.01)
    rod(s,WHITE,A(-.16,.10,0),A(-.262,.80,0),.036);rod(s,DARK,A(-.25,.72,0),A(-.284,.985,0),.024);rod(s,WHITE,A(.0,.40,0),A(-.20,.42,0),.036)
    s.ell(DARK,A(-.285,1.012,0),A(.115,.040,.115),X,UP,A(0,0,1));s.cone(DARK,A(-.25,1.015,0),A(-.06,1.012,0),.045,.028,.05)
    rod(s,WHITE,A(.38,.45,0),A(.47,1.18,0),.036);rod(s,WHITE,A(.30,.08,0),A(.40,.50,0),.036)
    rod(s,DARK,A(.46,1.16,-.20),A(.46,1.16,.20),.019);console(s,A(.49,1.30,0),-34,.12)
    for (k,z),o in zip(Zs,(0,np.pi)):
        a=ph+o;pd=C+A(np.cos(a),np.sin(a),0)*r;s.box(WHITE,(C+pd)/2+A(0,0,z*.087),A(r/2+.02,.017,.011),.008,A(np.cos(a),np.sin(a),0),A(-np.sin(a),np.cos(a),0))
        g=-D(13)+D(11)*np.cos(a+.5);t,u=tilt(g);pc=pd+A(0,0,z*.140);s.box(DARK,pc,A(.048,.012,.045),.008,t,u)
        an=pc+u*.099-t*.095;lg[k]=(an,t,A(1,.35,z*.03),u)
        rod(s,DARK,A(.46,1.16,z*.19),A(.31,1.175,z*.225),.021);ar[k]=(A(.335,1.20,z*.225),A(-.5,-1,z*.45))
    f.draw(s,lg,ar);s.lg=lg;s.f=f;return s,f.C+f.Rc@A(.10,.05,-.03)
def ellip(q):
    s=S();C=A(-.80,.345,0);r=.20;Pv=A(.60,.98,0);Ll=.60;B=1.36;ph=-2*np.pi*q;lg={};ar={};Z=.135
    s.box(WHITE,A(-.05,.035,0),A(.86,.035,.06),.015);foot(s,-.84,.31);foot(s,.74,.31)
    s.cyl(WHITE,C+A(0,-.0,0),.285,.058,A(0,0,1),.03);s.cyl(DARK,C,.20,.064,A(0,0,1),.01)
    rod(s,WHITE,A(.70,.06,0),A(.60,1.0,0),.045);rod(s,WHITE,A(.60,1.0,0),A(.60,1.42,0),.032);rod(s,DARK,A(.60,.98,-.20),A(.60,.98,.20),.030);console(s,A(.585,1.50,0),-26,.14);xs=[]
    for (k,z),o in zip(Zs,(0,np.pi)):
        a=ph+o;pn=C+A(np.cos(a),np.sin(a),0)*r;L=meet(pn,B,Pv,Ll,-1);bd=nz(L-pn);bu=A(-bd[1],bd[0],0)
        rod(s,DARK,C+A(0,0,z*.082),pn+A(0,0,z*.082),.022);s.cyl(DARK,pn+A(0,0,z*.11),.034,.034,A(0,0,1),.008)
        rod(s,WHITE,pn+A(0,0,z*Z),L+A(0,0,z*Z),.021);pc=pn+bd*.80+bu*.030+A(0,0,z*Z);s.box(DARK,pc,A(.165,.014,.068),.012,bd,bu);s.box(DARK,pc+bd*.155+bu*.018,A(.012,.026,.068),.010,bd,bu)
        an=pc+bu*.099-bd*.055;lg[k]=(an,bd,A(1,.3,z*.03),bu);xs.append(an)
        lv=nz(Pv-L);la=np.arctan2(lv[1],lv[0])+D(9);ld=A(np.cos(la),np.sin(la),0);zz=z*.215
        rod(s,WHITE,L+A(0,0,z*Z),L+A(0,0,zz),.017);s.cyl(DARK,L+A(0,0,z*(Z+.01)),.030,.026,A(0,0,1),.008);rod(s,WHITE,L+A(0,0,zz),Pv+A(0,0,zz),.021);s.cyl(DARK,Pv+A(0,0,zz),.042,.026,A(0,0,1),.008)
        kn=Pv+ld*.24+A(0,0,zz);top=kn+nz(ld+A(-.42,.0,0))*.46;rod(s,WHITE,Pv+A(0,0,zz),kn,.021);rod(s,DARK,kn,top,.021);ar[k]=(kn+(top-kn)*.68+A(-.02,0,z*.004),A(-.35,-1,z*.55))
    P=A(-.01,1.262+.010*np.cos(2*ph+.6),0);f=Fig(P,ori(5,5*np.cos(ph)),ori(6,-6*np.cos(ph)),ori(2));f.draw(s,lg,ar);s.lg=lg;s.f=f;s.ar=ar;return s,f.C+f.Rc@A(.10,.05,-.03)
def curls(s,m,c,r,R,n,cr,seed,keep=lambda p:True):
    """a coat: small balls spread evenly over an egg, blended just enough to read as curls"""
    for i in range(n):
        y=1-2*(i+.5)/n;w=np.sqrt(1-y*y);a=2.39996*i+seed;p=A(w*np.cos(a),y,w*np.sin(a))
        if keep(p): q=c+R@(p*r*.93);e=cr*(1+.18*np.sin(i*2.1+seed));s.cone(m,q,q+A(0,.001,0),e,e,cr*.55)
def dog(s,q,x,z,k,n,m,ear,o=0,chest=False,nose=NOSE):
    """A doodle. k: size, n: strides for each of the man's, so the paws keep up with the ground without sliding"""
    st=walk.V/n;du=.62;p=lambda a,b,c=0:A(x+a*k,b*k,z+c*k);b=.008*np.sin(4*np.pi*(n*q+o)+.6);nod=.012*np.sin(4*np.pi*(n*q+o));I=np.eye(3)
    def puff(a,c,r0,r1,j):      # a woolly leg: overlapping balls along the bone
        for i in range(j): t=i/(j-1);g=a+(c-a)*t;r=(r0+(r1-r0)*t)*(1+.07*(-1)**i)*k;s.cone(m,g,g+A(0,.001,0),r,r,.022*k)
    for front,sd,of in((0,-1,0),(1,-1,.25),(0,1,.5),(1,1,.75)):
        u=(n*q+o+of)%1;c=.185 if front else -.215
        if u<du: fx=c*k+st*(du/2-u);fy=0
        else: w=(u-du)/(1-du);fx=c*k+herm(-st*du/2,st*du/2,-st*(1-du)*.6,-st*(1-du)*.6,w);fy=.062*k*np.sin(np.pi*w)**1.3
        F=A(x+fx,.034*k+fy,z+sd*.074*k)
        if front: h=p(.170,.375+b,sd*.066);wr=F+A(-.004*k,.050*k,0);kn=ik(h,wr,.180*k,.170*k,A(-1,0,0));puff(h,kn,.066,.052,4);puff(kn,wr,.052,.047,4)
        else: h=p(-.190,.385+b,sd*.064);wr=F+A((-.045+.02*(u<du)*(.5-u))*k,.105*k,0);kn=ik(h,wr,.170*k,.165*k,X);puff(h,kn,.084,.060,4);puff(kn,wr,.056,.046,4);puff(wr,F,.045,.045,3)
        s.ell(m,F+A(.022*k,.004*k,0),A(.060,.038,.046)*k,X,UP,A(0,0,1),k=.02*k)
    c1,c2=p(.115,.435+b),p(-.145,.440+b);r1,r2=A(.165,.125,.108)*k,A(.175,.108,.100)*k
    s.ell(m,c1,r1,X,UP,A(0,0,1),k=.05*k);s.ell(m,c2,r2,X,UP,A(0,0,1),k=.08*k);curls(s,m,c1,r1,I,34,.040*k,.3,lambda v:v[0]>-.35);curls(s,m,c2,r2,I,34,.040*k,1.1,lambda v:v[0]<.45)
    nk=p(.215,.480+b);hd=p(.330,.665+b+nod);s.cone(m,nk,hd,.088*k,.074*k,.05*k)
    if chest:
        for v,(cx,cy,w) in enumerate(((.255,.485,.036),(.275,.435,.042),(.281,.385,.052),(.272,.335,.058),(.245,.290,.046))): s.ell(WHITE,p(cx,cy+b,.006*(-1)**v),A(.030,.042,w)*k,X,UP,A(0,0,1),k=.03*k)
    # head: round and mop-topped, a square bearded muzzle, long ears hanging past the jaw
    s.ell(m,hd,A(.098,.092,.090)*k,X,UP,A(0,0,1),k=.04*k);curls(s,m,hd+A(-.012,.018,0)*k,A(.092,.086,.086)*k,I,30,.030*k,.7,lambda v:v[1]>.15 and v[0]<.72)
    s.ell(m,hd+A(.105,-.032,0)*k,A(.070,.050,.056)*k,X,UP,A(0,0,1),k=.03*k);s.ell(m,hd+A(.098,-.080,0)*k,A(.050,.046,.046)*k,X,UP,A(0,0,1),k=.03*k)
    s.ell(nose,hd+A(.174,-.012,0)*k,A(.017,.017,.022)*k,X,UP,A(0,0,1),k=0)
    fl=.010*np.sin(4*np.pi*(n*q+o)-1.2)
    for sd in(-1,1):
        s.ell(NOSE,hd+A(.090,.022,sd*.050)*k,A(.012,.014,.011)*k,X,UP,A(0,0,1),k=0)
        e0=hd+A(-.012,.040,sd*.084)*k;e1=hd+A(-.020,-.115,sd*(.106+fl))*k
        for i in range(5): v=i/4;g=e0+(e1-e0)*v;rr=(.034+.020*np.sin(np.pi*min(1,v*.75+.1)))*k;s.ell(ear,g+A(.006*(-1)**i*k,0,0),A(1.12,1.0,.62)*rr,X,UP,A(0,0,1),k=.022*k)
    wg=.070*k*np.sin(2*np.pi*4*q+o*6);ts=[p(-.300,.500+b),p(-.365,.575+b,wg*.35/k),p(-.395,.655+b,wg*.7/k),p(-.375,.725+b,wg/k)]
    for g,r in zip(ts,(.036,.046,.050,.038)): s.cone(m,g,g+A(0,.001,0),r*k,r*k,.045*k)
    d=nz(hd-nk);c=nk+(hd-nk)*.30;s.cyl(BLUE,c,.103*k,.016*k,d,.006);return c+A(-.085,.050,0)*k
def lead(s,a,b,sag):
    P=[a+(b-a)*t-A(0,4*sag*t*(1-t),0) for t in np.linspace(0,1,6)]
    for u,v in zip(P,P[1:]): rod(s,BLUE,u,v,.0075)
def dogs(q):
    s=S();ph=2*np.pi*q;m=2*np.pi*(q-.05);P=A(-.02,.939-.013*np.cos(2*m),-.014*np.sin(m));yw=-5*np.cos(ph);f=Fig(P,ori(2,yw),ori(3,-yw*.7),ori(2,0));lg={}
    for k,z,o in(('L',-1,0),('R',1,.5)): x,y,a=walk.foot(q+o);t,u=tilt(a);lg[k]=(A(x-.02,y,z*.075),t,X,u)
    c=np.cos(ph);hR=f.sho['R']+A(.285+.012*c,-.385+.006*np.cos(2*m),.02);hL=f.sho['L']+A(-.20*c+.045,-.49+.05*c*c,-.03)
    a=dog(s,q,.92,.42,1.10,2,GOLD,GOLDEAR,chest=True);b=dog(s,q,1.50,-.26,.94,3,CREAM,CREAMEAR,.3,nose=BROWN)
    f.draw(s,lg,{'R':(hR,A(-1,-.35,.25)),'L':(hL,A(-1,-.12,-.35))});g=hR+A(.03,-.02,0);lead(s,g,a,.05);lead(s,g,b,.04);s.stripe=q*walk.V;return s,f.C+f.Rc@A(.10,.05,-.03)
#        pose, camera, look at, zoom, seconds a cycle, cycles in the file, share of the cycle for the row picture
K={'dogs':(dogs,(44,11),A(.60,.80,.05),.98,1.27,4,.02),
'tread':(tread,(62,11),A(.02,.96,0),.92,1.25,4,.02),
'climb':(climb,(80,10),A(.13,1.09,0),1.06,1.7,3,.02),
'bike':(bike,(62,11),A(-.0,.87,0),.83,1.1,4,.20),
'ellip':(ellip,(66,10),A(-.08,1.01,0),.97,1.5,3,.25)}
def frame(k,q,W=720,H=540):
    fn,v,l,z=K[k][:4];s,g=fn(q);return render(s,v,l,z,g,W,H,ga=.85,gr=.085,stripe=getattr(s,'stripe',-99))
def film(k,out,crf='18'):
    """One cycle drawn once, laid down a few times so the loop's seam comes round less often."""
    import subprocess,cv2
    sec,n=K[k][4:6];N=round(sec*30);fr=[frame(k,i/N) for i in range(N)]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x540','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-profile:v','high','-crf',crf,'-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',f'{out}/{k}.mp4'],stdin=subprocess.PIPE)
    for _ in range(n):
        for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close();p.wait();cv2.imwrite(f'{out}/{k}.jpg',fr[0][:,:,::-1],[1,86])
    if k=='dogs':   # the row picture is a closer look at the two of them
        s,_=dogs(.02);im=render(s,(30,9),A(1.2,.46,0),.47,None,stripe=s.stripe)[:,:,::-1];cv2.imwrite(f'{out}/{k}.webp',cv2.resize(im[:,72:612],(216,216),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84]);return
    im=frame(k,K[k][6])[:,:,::-1].copy();d=np.abs(im.astype(int)-im[2,2].astype(int));a=im.astype(int);on=(a.max(2)-a.min(2)>75)|(a.sum(2)<330)|(a.min(2)>232);ys,xs=np.where(on)
    y0,y1=np.percentile(ys,.3),np.percentile(ys,99.7);x0,x1=np.percentile(xs,.3),np.percentile(xs,99.7);w=int(min(max(y1-y0,x1-x0)*1.10,540));t=int(np.clip((y0+y1)/2-w/2,0,540-w));l=int(np.clip((x0+x1)/2-w/2,0,720-w))
    cv2.imwrite(f'{out}/{k}.webp',cv2.resize(im[t:t+w,l:l+w],(216,216),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,84])
    df=[np.abs(fr[i].astype(int)-fr[i-1].astype(int)).mean() for i in range(N)];print(k,N,'frames; change between frames: usual',round(float(np.median(df)),2),'biggest',round(max(df),2),'at',int(np.argmax(df)),'at the seam',round(df[0],2),flush=True)
if __name__=='__main__':
    import sys
    for k in (sys.argv[2].split(',') if len(sys.argv)>2 else K): film(k,sys.argv[1])
