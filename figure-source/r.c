// clay figure renderer: smooth-blended primitives, soft shadow, ambient occlusion
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct{float x,y,z;}V;
#define V3(a,b,c) ((V){a,b,c})
static inline V add(V a,V b){return V3(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline V sub(V a,V b){return V3(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V mul(V a,float s){return V3(a.x*s,a.y*s,a.z*s);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline float len(V a){return sqrtf(dot(a,a));}
static inline V nrm(V a){return mul(a,1.f/(len(a)+1e-9f));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
// prim: 24 floats: type,mat,k, a(3),b(3),r1,r2, ax(3),ay(3),az(3) , bound c(3), R
typedef struct{int type,mat;float k;V a,b;float r1,r2;V X,Y,Z;V c;float R;}P;
#define MAXP 320
#define NM 17
typedef struct{int n;P p[MAXP];}Sc;
static inline float rcone(V p,const P*q){V ba=sub(q->b,q->a);float l2=dot(ba,ba),rr=q->r1-q->r2,a2=l2-rr*rr,il2=1.f/l2;V pa=sub(p,q->a);float y=dot(pa,ba),z=y-l2;V t=sub(mul(pa,l2),mul(ba,y));float x2=dot(t,t),y2=y*y*l2,z2=z*z*l2;float k=(rr>0?1:rr<0?-1:0)*rr*rr*x2;
 if((z>0?1:-1)*a2*z2>k)return sqrtf(x2+z2)*il2-q->r2; if((y>0?1:-1)*a2*y2<k)return sqrtf(x2+y2)*il2-q->r1; return (sqrtf(x2*a2*il2)+y*rr)*il2-q->r1;}
static inline float pd(V p,const P*q){ if(q->type==0)return rcone(p,q);
 V d=sub(p,q->a);V l=V3(dot(d,q->X),dot(d,q->Y),dot(d,q->Z));
 if(q->type==1){V r=q->b;V u=V3(l.x/r.x,l.y/r.y,l.z/r.z),w=V3(u.x/r.x,u.y/r.y,u.z/r.z);float k0=len(u),k1=len(w);return k0<1e-4f?-fminf(r.x,fminf(r.y,r.z)):k0*(k0-1)/k1;}
 if(q->type==2){V e=V3(fabsf(l.x)-q->b.x+q->r1,fabsf(l.y)-q->b.y+q->r1,fabsf(l.z)-q->b.z+q->r1);V m=V3(fmaxf(e.x,0),fmaxf(e.y,0),fmaxf(e.z,0));return len(m)+fminf(fmaxf(e.x,fmaxf(e.y,e.z)),0)-q->r1;}
 {float dx=sqrtf(l.x*l.x+l.z*l.z)-q->b.x+q->r1,dy=fabsf(l.y)-q->b.y+q->r1;float a=fmaxf(dx,0),b=fmaxf(dy,0);return fminf(fmaxf(dx,dy),0)+sqrtf(a*a+b*b)-q->r1;}}
static float map(const Sc*s,V p,int*mat){float g[NM];for(int i=0;i<NM;i++)g[i]=1e3f;float best=1e3f;
 for(int i=0;i<s->n;i++){const P*q=&s->p[i];float lb=len(sub(p,q->c))-q->R;if(lb>best+.12f&&lb>g[q->mat]+q->k)continue; if(lb>.6f){if(lb<g[q->mat]){g[q->mat]=lb;if(lb<best)best=lb;}continue;}
  float d=pd(p,q),o=g[q->mat],k=q->k;if(k>0&&o<900){float h=fmaxf(k-fabsf(d-o),0)/k;d=fminf(d,o)-h*h*k*.25f;}else d=fminf(d,o);g[q->mat]=d;if(d<best)best=d;}
 int m=0;float r=1e3f;for(int i=0;i<NM;i++)if(g[i]<r){r=g[i];m=i;}if(mat)*mat=m;return r;}
static V nor(const Sc*s,V p){float e=.0015f;V n=V3(0,0,0);const float K[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};for(int i=0;i<4;i++){V k=V3(K[i][0],K[i][1],K[i][2]);n=add(n,mul(k,map(s,add(p,mul(k,e)),0)));}return nrm(n);}
static float shadow(const Sc*s,V o,V d){float res=1,t=.02f;for(int i=0;i<44&&t<3.2f;i++){float h=map(s,add(o,mul(d,t)),0);res=fminf(res,.5f+.5f*h/(.115f*t+.004f));if(res<0.005f)break;t+=cl(h*.75f,.012f,.16f);if(o.y+d.y*t>2.1f)break;}res=cl(res,0,1);return res*res*(3-2*res);}
static float ao(const Sc*s,V p,V n){float o=0,sc=1;for(int i=0;i<5;i++){float h=.012f+.055f*i;o+=(h-map(s,add(p,mul(n,h)),0))*sc;sc*=.8f;}return cl(1-1.35f*o,0,1);}
typedef struct{V ro,f,r,u;float zoom;V bg;V glow;float gr,ga;float stripe;V mats[NM];}Cam;
static V shade(const Sc*s,const Cam*c,float px,float py,int*id){
 V o=add(c->ro,add(mul(c->r,px*c->zoom),mul(c->u,py*c->zoom))),d=nrm(add(c->f,add(mul(c->r,px*.10f),mul(c->u,py*.10f))));
 V L=nrm(V3(c->r.x*-.55f-c->f.x*.45f,1.15f,c->r.z*-.55f-c->f.z*.45f));
 float tp=d.y<-1e-4f?-o.y/d.y:1e3f,t=0;int m=0,hit=0;float tm=fminf(tp,9.f);
 for(int i=0;i<110&&t<tm;i++){float h=map(s,add(o,mul(d,t)),&m);if(h<.0007f){hit=1;break;}t+=h*.93f;}
 V col;if(hit){V p=add(o,mul(d,t)),n=nor(s,p);float nl=cl(dot(n,L),0,1),sh=nl>0?shadow(s,add(p,mul(n,.006f)),L):0,A=ao(s,p,n);V b=c->mats[m];
  if(c->ga>0&&(m==1||m==2||m==0||m==4)){V q=sub(p,c->glow);float g=c->ga*expf(-dot(q,q)/(c->gr*c->gr));V G=V3(1.0f,.30f,.055f);b=add(mul(b,1-g),mul(G,g));}
  float sky=.5f+.5f*n.y,rim=powf(1-cl(-dot(n,d),0,1),3.f);
  float k=1.02f*nl*sh;V amb=V3(.40f*A,.44f*A,.54f*A);float up=.55f+.45f*sky;
  col=V3(b.x*(k*1.04f+amb.x*up)+rim*.05f*A,b.y*(k*.99f+amb.y*up)+rim*.055f*A,b.z*(k*.92f+amb.z*up)+rim*.07f*A);*id=m+1;}
 else if(tp<30.f){V p=add(o,mul(d,tp));float sh=1,A=1;if(p.x*p.x+p.z*p.z<9){sh=shadow(s,add(p,V3(0,.004f,0)),L);A=ao(s,p,V3(0,1,0));}
  float w=.70f+.30f*sh;w*=.72f+.28f*A;V tint=V3(.86f+.14f*w,.90f+.10f*w,1);col=V3(c->bg.x*w*tint.x,c->bg.y*w*tint.y,c->bg.z*w);
  if(c->stripe>-50){float q=(p.x+c->stripe)/.62f;q=fabsf(q-floorf(q)-.5f)*.62f;float a=cl((.011f-fabsf(q))/.004f,0,1)*(fabsf(p.z)<.46f?1:0)*.55f;col=add(mul(col,1-a),mul(V3(1,1,1),a*w));}*id=0;}
 else{col=c->bg;*id=0;}return col;}
void render(int n,const float*in,const float*cam,const float*mats,int W,int H,unsigned char*out){
 Sc s;s.n=n;for(int i=0;i<n;i++){const float*q=in+i*24;P*p=&s.p[i];p->type=q[0];p->mat=q[1];p->k=q[2];p->a=V3(q[3],q[4],q[5]);p->b=V3(q[6],q[7],q[8]);p->r1=q[9];p->r2=q[10];p->X=V3(q[11],q[12],q[13]);p->Y=V3(q[14],q[15],q[16]);p->Z=V3(q[17],q[18],q[19]);p->c=V3(q[20],q[21],q[22]);p->R=q[23];}
 Cam c;c.ro=V3(cam[0],cam[1],cam[2]);c.f=V3(cam[3],cam[4],cam[5]);c.r=V3(cam[6],cam[7],cam[8]);c.u=V3(cam[9],cam[10],cam[11]);c.zoom=cam[12];c.bg=V3(cam[13],cam[14],cam[15]);c.glow=V3(cam[16],cam[17],cam[18]);c.gr=cam[19];c.ga=cam[20];c.stripe=cam[21];
 for(int i=0;i<NM;i++)c.mats[i]=V3(mats[i*3],mats[i*3+1],mats[i*3+2]);
 V*buf=malloc(sizeof(V)*W*H);int*id=malloc(sizeof(int)*W*H);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++)buf[y*W+x]=shade(&s,&c,(2.f*(x+.5f)-W)/H,(H-2.f*(y+.5f))/H,&id[y*W+x]);
 #pragma omp parallel for schedule(dynamic,4)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V v=buf[y*W+x];int e=0;for(int j=-1;j<=1&&!e;j++)for(int i=-1;i<=1;i++){int X=x+i,Y=y+j;if(X<0||Y<0||X>=W||Y>=H)continue;V w=buf[Y*W+X];if(id[Y*W+X]!=id[y*W+x]||fabsf(w.x-v.x)+fabsf(w.y-v.y)+fabsf(w.z-v.z)>.16f){e=1;break;}}
  if(e){V a=V3(0,0,0);int q;const float S[6][2]={{.17,.08},{.5,.25},{.83,.42},{.17,.58},{.5,.75},{.83,.92}};for(int k=0;k<6;k++){V w=shade(&s,&c,(2.f*(x+S[k][0])-W)/H,(H-2.f*(y+S[k][1]))/H,&q);w.x=cl(w.x,0,1);w.y=cl(w.y,0,1);w.z=cl(w.z,0,1);a=add(a,w);}v=mul(a,1.f/6);}
  float q[3]={v.x,v.y,v.z};for(int k=0;k<3;k++){float g=cl(q[k],0,1);g=g<=.0031308f?12.92f*g:1.055f*powf(g,1/2.4f)-.055f;out[(y*W+x)*3+k]=(unsigned char)(g*255+.5f);}}
 free(buf);free(id);}
