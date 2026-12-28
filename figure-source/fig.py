import numpy as np, ctypes
import os
lib=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'r.so'))   # gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC r.c -o r.so -lm
A=lambda *v:np.array(v,float)
nz=lambda v:v/(np.linalg.norm(v)+1e-9)
UP=A(0,1,0)
SKIN,SHIRT,SHORT,SHOE,SOLE,CAP,DARK,WOOD,WHITE,ACC,GOLD,GOLDEAR,CREAM,CREAMEAR,BLUE,NOSE,BROWN=range(17)
lin=lambda h:[(lambda c:c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5)]
MATS=np.array([lin(h) for h in('#e0a27c','#2b55d0','#172a6b','#f4f6fb','#ff7a3d','#ff7a3d','#28325c','#e9b98a','#f7f9ff','#ff7a3d','#d99a58','#c07a38','#f3e7d3','#dcb78a','#2f66e8','#2b2422','#6e4437')],np.float32)
BG=lin('#cfdcf6')
class S:
    def __init__(s): s.p=[]
    def raw(s,t,m,k,a,b,r1,r2,X=A(1,0,0),Y=UP,Z=A(0,0,1),c=None,R=1):
        s.p.append([t,m,k,*a,*b,r1,r2,*X,*Y,*Z,*(a if c is None else c),R])
    def cone(s,m,a,b,r1,r2,k=.03): s.raw(0,m,k,a,b,r1,r2+1e-5,c=(a+b)/2,R=np.linalg.norm(b-a)/2+max(r1,r2))
    def ell(s,m,c,r,X,Y,Z,k=.05): s.raw(1,m,k,c,r,0,0,X,Y,Z,R=max(r))
    def box(s,m,c,h,rd=.015,X=A(1,0,0),Y=UP,Z=A(0,0,1),k=0): s.raw(2,m,k,c,h,rd,0,X,Y,Z,R=np.linalg.norm(h))
    def cyl(s,m,c,r,h,ax,rd=.01,k=0):
        Y=nz(ax);X=nz(np.cross(Y,A(.3,.5,.81)));s.raw(3,m,k,c,A(r,h,0),rd,0,X,Y,np.cross(X,Y),R=np.hypot(r,h))
def ik(a,c,l1,l2,pole):
    d=c-a;L=np.linalg.norm(d);L2=min(L,(l1+l2)*.9995);u=d/(L+1e-9);x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=np.sqrt(max(l1*l1-x*x,0))
    p=pole-u*np.dot(pole,u);return a+u*x+nz(p)*h
def rot(ax,deg):
    ax=nz(ax);t=np.radians(deg);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
# orientation: columns forward, up, right. pitch>0 leans forward, yaw>0 turns left
def ori(pitch=0,yaw=0,roll=0): return rot(UP,yaw)@rot(A(0,0,1),-pitch)@rot(A(1,0,0),roll)
BR=[0]
TH,SH,UA,FA=.43,.42,.285,.265
class Fig:
    """pel: pelvis centre, Rp/Rc/Rh pelvis, chest, head orientation; ank/toe per side (L,R); hand per side"""
    def __init__(f,pel,Rp,Rc,Rh=None):
        f.P=pel;f.Rp=Rp;f.Rc=Rc;f.Rh=Rc if Rh is None else Rh
        f.W=pel+Rp[:,1]*.13; f.C=f.W+Rc[:,1]*.17; f.SH=f.W+Rc[:,1]*.33; f.N=f.SH+Rc[:,1]*.075; f.H=f.N+f.Rh[:,1]*.135+f.Rh[:,0]*.022
        f.hip={s:pel+Rp@A(0,-.035,z) for s,z in(('L',-.095),('R',.095))}
        f.sho={s:f.SH+Rc@A(0,-.01,z) for s,z in(('L',-.178),('R',.178))}
    def draw(f,s,legs,arms):
        Rp,Rc,Rh=f.Rp,f.Rc,f.Rh
        # torso
        s.ell(SHIRT,f.C+Rc[:,0]*(.012+.004*BR[0]),A(.112*(1+.035*BR[0]),.185,.158*(1+.018*BR[0])),*Rc.T,k=.07)
        s.ell(SHIRT,f.W+Rp[:,0]*.012-Rp[:,1]*.01,A(.112,.13,.142),*Rp.T,k=.09)
        s.cone(SHIRT,f.sho['L']+Rc@A(0,.0,.03),f.sho['R']+Rc@A(0,.0,-.03),.066,.066,.07)
        s.cone(SHIRT,f.SH,f.N-Rc[:,1]*.015,.075,.056,.05)
        s.ell(SHORT,f.P-Rp[:,1]*.005,A(.118,.105,.158),*Rp.T,k=.06)
        # head, cap with a brim so the way he faces is clear
        s.cone(SKIN,f.N-Rc[:,1]*.02,f.H-Rh[:,1]*.04,.05,.048,.04)
        s.ell(SKIN,f.H,A(.099,.120,.089),*Rh.T,k=.04)
        s.ell(SKIN,f.H+Rh@A(.099,-.014,0),A(.021,.021,.015),*Rh.T,k=.025)
        s.ell(CAP,f.H+Rh@A(-.006,.046,0),A(.107,.088,.098),*Rh.T,k=.02)
        s.ell(CAP,f.H+Rh@A(.108,.038,0),A(.082,.012,.072),*(Rh@rot(A(0,0,1),-8)).T,k=.02)
        for q in 'LR':
            h=f.hip[q];an,toe,pole=legs[q][:3];fu=legs[q][3] if len(legs[q])>3 else None
            kn=ik(h,an,TH,SH,pole);f.__dict__['kn'+q]=kn
            s.cone(SHORT,h,h+(kn-h)*.70,.094,.079,.05)
            s.cone(SKIN,h+(kn-h)*.5,kn,.068,.054,.03); s.cone(SKIN,kn,an,.053,.036,.03)
            back=nz(np.cross(np.cross(an-h,pole),an-kn)); mid=kn+(an-kn)*.33
            bb=-nz(pole-nz(an-kn)*np.dot(pole,nz(an-kn))); s.ell(SKIN,mid+bb*.016,A(.045,.10,.045),*(lambda y:(nz(np.cross(y,A(.2,.4,.9))),y,np.cross(nz(np.cross(y,A(.2,.4,.9))),y)))(nz(kn-an)),k=.04)
            t=nz(toe); u=nz(fu) if fu is not None else nz(UP-t*np.dot(UP,t)); r=np.cross(t,u)
            s.cone(SHOE,an+t*-.035-u*.028,an+t*.135-u*.044,.044,.033,.03); s.cone(SHOE,an+u*.02,an-u*.03,.042,.044,.03)
            s.ell(SOLE,an+t*.045-u*.070,A(.132,.014,.046),t,u,r,k=0)
            sh=f.sho[q];hd,pl=arms[q][:2]
            el=ik(sh,hd,UA,FA,pl)
            s.cone(SHIRT,sh,sh+(el-sh)*.62,.062,.054,.05); s.cone(SKIN,sh+(el-sh)*.45,el,.043,.037,.03); s.cone(SKIN,el,hd,.038,.028,.03)
            hx=nz(hd-el); s.ell(SKIN,hd+hx*.03,A(.034,.048,.03),*(lambda y:(nz(np.cross(y,A(.2,.4,.9))),y,np.cross(nz(np.cross(y,A(.2,.4,.9))),y)))(hx),k=.03)
def dumb(s,c,ax,r=.062,w=.12):
    ax=nz(ax);s.cyl(DARK,c,.014,w,ax,.004)
    for g in(-1,1): s.cyl(DARK,c+ax*g*(w-.025),r,.034,ax,.012)
def render(s,view,look,zoom,glow=None,W=720,H=540,stripe=-99,ga=.9,gr=.10):
    yaw,pit=np.radians(view);f=-A(np.cos(pit)*np.cos(yaw),np.sin(pit),np.cos(pit)*np.sin(yaw));r=nz(np.cross(f,UP));u=np.cross(r,f);ro=look-f*4
    g=A(0,0,0) if glow is None else glow
    cam=np.array([*ro,*f,*r,*u,zoom,*BG,*g,gr,0 if glow is None else ga,stripe],np.float32)
    P=np.array(s.p,np.float32);out=np.zeros((H,W,3),np.uint8)
    lib.render(len(P),P.ctypes.data_as(ctypes.c_void_p),cam.ctypes.data_as(ctypes.c_void_p),MATS.ctypes.data_as(ctypes.c_void_p),W,H,out.ctypes.data_as(ctypes.c_void_p));return out
