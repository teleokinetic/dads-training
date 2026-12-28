from moves import *
V=1.24  # ground travel per full stride: feet and floor marks share it, so nothing slides
STANCE=.60;X0=.335
def rv(a,x,y): c,s=np.cos(a),np.sin(a);return np.array([c*x-s*y,s*x+c*y])
def herm(p0,p1,m0,m1,w): return p0*(2*w**3-3*w*w+1)+m0*(w**3-2*w*w+w)+p1*(-2*w**3+3*w*w)+m1*(w**3-w*w)
D=np.radians
def stance(u):
    """ankle x,y and foot angle (toes up +). Rolls heel -> flat -> ball of the foot."""
    fx=X0-V*u                       # where the flat foot's ankle would be, carried back by the floor
    if u<.10: a=D(18)*(1-E3(u/.10));h=np.array([fx-.045,0]);r=h+rv(a,.045,.085);return r[0],r[1],a
    if u<.34: return fx,.085,0
    a=-D(46)*((u-.34)/(STANCE-.34))**1.7;b=np.array([fx+.13,.025]);r=b+rv(a,-.13,.060);return r[0],r[1],a
def foot(u):
    u%=1
    if u<=STANCE: return stance(u)
    w=(u-STANCE)/(1-STANCE);x0,y0,a0=stance(STANCE);x1,y1,a1=stance(0)
    return herm(x0,x1,.10,-.10,w),herm(y0,y1,.10,-.06,w)+.018*np.sin(np.pi*w)**2,herm(a0,a1,-.1,.0,min(1,w/.9)) if w<.9 else a1
def carry(q):
    s=S();ph=2*np.pi*q;m=2*np.pi*(q-.05)
    # body: lowest just after a foot lands, highest over the standing foot, drifting toward it
    P=A(.0,.939-.013*np.cos(2*m),-.016*np.sin(m));yw=-5*np.cos(ph)   # hip goes forward with its own leg
    f=Fig(P,ori(2,yw),ori(3,-yw*.8),ori(1,0));legs={};an={}
    for k,z,o in(('L',-1,0),('R',1,.5)):
        x,y,a=foot(q+o);t=A(np.cos(a),np.sin(a),0);an[k]=(x,y,a);legs[k]=(A(x,y,z*.075),t,X,A(-np.sin(a),np.cos(a),0))
    c=np.cos(ph)     # free (left) arm swings with the right leg; the loaded arm barely moves
    hR=f.sho['R']+A(.02+.025*c,-.538,.065);hL=f.sho['L']+A(-.165*c+.03,-.50+.05*c*c,-.05)
    f.draw(s,legs,{'R':(hR,A(-1,0,.2)),'L':(hL,A(-1,-.1,-.3))});dumb(s,hR+A(0,-.05,0),X,.07,.13);s.stripe=q*V;s.an=an;s.f=f;return s,f.W+A(.02,-.01,-.12)
M['carry']=(carry,(-0+46,11),A(0,.80,0),.60,[(1.3,0,1)])
if __name__=='__main__':
    import cv2
    ks=[]
    for i in range(40):
        q=i/40;s,_=carry(q);f=s.f
        for k in'LR':
            h,kn=f.hip[k],getattr(f,'kn'+k);x,y,_=s.an[k];a=A(x,y,h[2]);ks.append((k,q,np.linalg.norm(h[:2]-a[:2]),180-np.degrees(np.arccos(np.clip(np.dot(nz(h-kn),nz(A(x,y,(-.075 if k=='L' else .075))-kn)),-1,1)))))
    L=[r for r in ks if r[0]=='L'];print('reach max',round(max(r[2] for r in L),3),'(leg .85)');print('left knee bend through stride',[round(r[3]) for r in L[::4]])
    def fr(q,yaw): s,g=carry(q);return render(s,(yaw,8),A(0,.80,0),.56,g,300,400,stripe=s.stripe)
    cv2.imwrite('walk.png',np.vstack([np.hstack([fr(i/8,y) for i in range(8)]) for y in(88,46)])[:,:,::-1])
