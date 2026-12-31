// relief.cpp : diorama height-field renderer (animated terrain, water, strata, clouds, dust, glow ribbons)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <map>
#include <fstream>
#include <sstream>
#include <algorithm>
#include <omp.h>
using namespace std; typedef float f; typedef uint8_t u8;
struct V{f x,y,z;V(f a=0):x(a),y(a),z(a){}V(f a,f b,f c):x(a),y(b),z(c){}};
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,f s){return V(a.x*s,a.y*s,a.z*s);}static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline f dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline V norm(V a){return a*(1/sqrtf(dot(a,a)+1e-20f));}static inline f cl(f x,f a=0,f b=1){return x<a?a:x>b?b:x;}
static inline f ss(f a,f b,f x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}static inline V mix(V a,V b,f t){return a+(b-a)*t;}static inline f mix(f a,f b,f t){return a+(b-a)*t;}
static inline V rgb(int r,int g,int b){auto q=[](int v){return powf(v/255.f,2.2f);};return V(q(r),q(g),q(b));}
const int W=3500,H=4100;const f X0=-17.5f,Y0=-20.5f,C=.01f;const f X1=17.5f,Y1=20.5f,ZB=-4.4f;
template<class T>vector<T> rd(const char*p,size_t n){vector<T>v(n);FILE*q=fopen(p,"rb");if(!q||fread(v.data(),sizeof(T),n,q)!=n){fprintf(stderr,"read %s\n",p);exit(1);}fclose(q);return v;}
struct G{int w,h;vector<f>d;f at(int x,int y)const{x=x<0?0:x>=w?w-1:x;y=y<0?0:y>=h?h-1:y;return d[(size_t)y*w+x];}
 inline f s(f x,f y)const{ // x,y in this grid's cells (centre at .5)
  x-=.5f;y-=.5f;x=cl(x,0,w-1.001f);y=cl(y,0,h-1.001f);int i=(int)x,j=(int)y;f a=x-i,b=y-j;const f*p=&d[(size_t)j*w+i];return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[w]*(1-a)+p[w+1]*a)*b;}};
static void half(const G&a,G&b){b.w=a.w/2;b.h=a.h/2;b.d.resize((size_t)b.w*b.h);
#pragma omp parallel for
 for(int y=0;y<b.h;y++)for(int x=0;x<b.w;x++){const f*p=&a.d[(size_t)2*y*a.w+2*x];b.d[(size_t)y*b.w+x]=.25f*(p[0]+p[1]+p[a.w]+p[a.w+1]);}}
struct Tex{int w,h;vector<u8>d;};struct TexP{vector<Tex>m;
 void load(const char*p){Tex t;t.w=W;t.h=H;auto v=rd<u8>(p,(size_t)W*H*3);t.d.resize((size_t)W*H*4);for(size_t i=0;i<(size_t)W*H;i++)for(int k=0;k<3;k++)t.d[4*i+k]=v[3*i+k];m.push_back(move(t));
  for(int l=0;l<5;l++){Tex&a=m.back();Tex b;b.w=a.w/2;b.h=a.h/2;b.d.resize((size_t)b.w*b.h*4);for(int y=0;y<b.h;y++)for(int x=0;x<b.w;x++)for(int k=0;k<3;k++){const u8*q=&a.d[4*((size_t)2*y*a.w+2*x)+k];b.d[4*((size_t)y*b.w+x)+k]=(q[0]+q[4]+q[4*a.w]+q[4*a.w+4]+2)/4;}m.push_back(move(b));}}
 inline V b(int l,f gx,f gy)const{const Tex&t=m[l];f s=1.f/(1<<l);f x=cl(gx*s-.5f,0,t.w-1.001f),y=cl(gy*s-.5f,0,t.h-1.001f);int i=x,j=y;f a=x-i,b=y-j;const u8*p=&t.d[4*((size_t)j*t.w+i)],*q=p+4*t.w;f o[3];for(int k=0;k<3;k++)o[k]=(p[k]*(1-a)+p[k+4]*a)*(1-b)+(q[k]*(1-a)+q[k+4]*a)*b;return V(o[0],o[1],o[2]);}
 V s(f lod,f gx,f gy)const{lod=cl(lod,0,4.99f);int l=lod;f a=lod-l;V v=b(l,gx,gy);if(a>.02f)v=mix(v,b(l+1,gx,gy),a);v=v*(1/255.f);return V(powf(v.x,2.2f),powf(v.y,2.2f),powf(v.z,2.2f));}};
template<class T>static inline f bl(const vector<T>&d,f gx,f gy){f x=cl(gx-.5f,0,W-1.001f),y=cl(gy-.5f,0,H-1.001f);int i=x,j=y;f a=x-i,b=y-j;const T*p=&d[(size_t)j*W+i];return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[W]*(1-a)+p[W+1]*a)*b;}
// ---- data
vector<f>h0,Hs,Ff,Af,Ab;vector<u8>M,ind,land,rdist,rid,nz;vector<uint16_t>ordr,ral;TexP alb,low;G c1,c2;G hm[7];// height mips (static, km)
G Z[8];vector<f>mx,mx2;int mw,mh,mw2,mh2;const int B=16,B2=128;G shad,cdep;
// ---- params
map<string,int>PI;vector<vector<f>>PF;vector<f>*P;
static f p(const char*n){auto i=PI.find(n);if(i==PI.end()){fprintf(stderr,"param %s\n",n);exit(1);}return (*P)[i->second];}
struct Q{f sink,dust,snow,frostT,frostA,dry,cloud,cmix,cT,rain,r[5],rw,rdry,flowT,ex,rg[4],sed,sedg,plate,plT,ind,dim,cut,ao,ax,ay,az,sunI,amb,haze,rtn,mag,sinkW;V L;f tel;}q;
const f WW=.30f;
static inline f sinkU(size_t i){return (q.sink*(1+WW)-ordr[i]*(1/65535.f))/WW;}
static inline f sinkS(f u){u=cl(u);return u*u*(3-2*u);}
static f vn(int x,int y,int z){uint32_t n=x*374761393u+y*668265263u+z*2147483647u*1u+z*1274126177u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&0xffff)/65535.f;}
static f vnoise(f x,f y,f z){int i=floorf(x),j=floorf(y),k=floorf(z);f a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);f r=0;for(int d=0;d<8;d++)r+=vn(i+(d&1),j+(d>>1&1),k+(d>>2))*((d&1)?a:1-a)*((d>>1&1)?b:1-b)*((d>>2)?c:1-c);return r;}
static f fb(f x,f y,f z,int o){f a=.5,s=0;for(int i=0;i<o;i++){s+=a*vnoise(x,y,z);x=x*2.03f+3.1f;y=y*2.01f+7.7f;z=z*2.02f+1.3f;a*=.5f;}return s;}
// tileable 3D noise for clouds
const int N3=96;vector<f>n3;
static void mk3(){n3.resize(N3*N3*N3);
 #pragma omp parallel for
 for(int z=0;z<N3;z++)for(int y=0;y<N3;y++)for(int x=0;x<N3;x++){f s=0,a=.55f;for(int o=0,fr=4;o<4;o++,fr*=2){f X=(f)x/N3*fr,Y=(f)y/N3*fr,ZZ=(f)z/N3*fr;int i=X,j=Y,k=ZZ;f A=X-i,B_=Y-j,Cc=ZZ-k;
   f best=9;for(int dz=-1;dz<2;dz++)for(int dy=-1;dy<2;dy++)for(int dx=-1;dx<2;dx++){int I=(i+dx+fr)%fr,J=(j+dy+fr)%fr,K=(k+dz+fr)%fr;f ux=dx+vn(I+o*91,J,K)-A,uy=dy+vn(I,J+o*57+13,K)-B_,uz=dz+vn(I,J,K+o*37+29)-Cc;best=min(best,ux*ux+uy*uy+uz*uz);}
   s+=a*(1-min(1.f,sqrtf(best)));a*=.5f;}n3[(size_t)(z*N3+y)*N3+x]=s;}
 f lo=9,hi=-9;for(f v:n3){lo=min(lo,v);hi=max(hi,v);}for(f&v:n3)v=(v-lo)/(hi-lo);}
static inline f tn(f x,f y,f z){x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=N3;y*=N3;z*=N3;int i=min(N3-1,(int)x),j=min(N3-1,(int)y),k=min(N3-1,(int)z);f a=x-i,b=y-j,c=z-k;int i1=i+1==N3?0:i+1,j1=j+1==N3?0:j+1,k1=k+1==N3?0:k+1;
 #define A3(I,J,K) n3[(size_t)((K)*N3+(J))*N3+(I)]
 f u=(A3(i,j,k)*(1-a)+A3(i1,j,k)*a)*(1-b)+(A3(i,j1,k)*(1-a)+A3(i1,j1,k)*a)*b,v=(A3(i,j,k1)*(1-a)+A3(i1,j,k1)*a)*(1-b)+(A3(i,j1,k1)*(1-a)+A3(i1,j1,k1)*a)*b;return u*(1-c)+v*c;}
static f lastS=-99,lastE=-99,lastZ=-99,lastL=-99;
static void field(){ // terrain for this frame
 if(q.sink==lastS&&q.ex==lastE&&q.sinkW==lastZ&&q.L.x==lastL)return;lastS=q.sink;lastE=q.ex;lastZ=q.sinkW;lastL=q.L.x;
 Z[0].w=W;Z[0].h=H;Z[0].d.resize((size_t)W*H);
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){size_t i=(size_t)y*W+x;f h=h0[i];f z;if(land[i]<128&&h<.02f)z=0;else{if(h<.004f)h=.004f;if(M[i]&&q.sink>0){f u=sinkU(i);f s=sinkS(u)*M[i]*(1/255.f)*q.sinkW;h=h+(Hs[i]-h)*s;}z=h*q.ex;}Z[0].d[i]=z;}
 for(int l=1;l<8;l++)half(Z[l-1],Z[l]);
 mw=W/B+1;mh=H/B+1;mx.assign(mw*mh,0);
 #pragma omp parallel for
 for(int b=0;b<mh;b++)for(int a=0;a<mw;a++){f m=0;for(int y=max(0,b*B-1);y<=min(H-1,b*B+B);y++)for(int x=max(0,a*B-1);x<=min(W-1,a*B+B);x++)m=max(m,Z[0].d[(size_t)y*W+x]);mx[b*mw+a]=m;}
 // sun shadow sweep on half grid
 const G&z=Z[1];int w=z.w,hh=z.h;shad.w=w;shad.h=hh;shad.d.assign((size_t)w*hh,0);f lx=q.L.x,ly=q.L.y;f hl=sqrtf(lx*lx+ly*ly);lx/=hl;ly/=hl;
 bool ym=fabsf(ly)>=fabsf(lx);f sl=ym?lx/fabsf(ly):ly/fabsf(lx);f dl=2*C*sqrtf(1+sl*sl)*q.tel;int n=ym?hh:w,mN=ym?w:hh,dir=(ym?ly:lx)>0?1:-1;vector<f>prev(mN,-9),cur(mN);
 for(int k=0;k<n;k++){int r=dir>0?n-1-k:k;
  for(int m=0;m<mN;m++){f v=-9;if(k){f u=cl(m+sl,0,mN-1.001f);int i=u;f a=u-i;f pz=ym?z.d[(size_t)(r+dir)*w+i]*(1-a)+z.d[(size_t)(r+dir)*w+i+1]*a:z.d[(size_t)i*w+r+dir]*(1-a)+z.d[(size_t)(i+1)*w+r+dir]*a;v=max(pz,prev[i]*(1-a)+prev[i+1]*a)-dl;}cur[m]=v;f zz=ym?z.d[(size_t)r*w+m]:z.d[(size_t)m*w+r];(ym?shad.d[(size_t)r*w+m]:shad.d[(size_t)m*w+r])=1-ss(.0f,.07f,v-zz);}
  swap(prev,cur);}
}
struct Hit{f t;int k;V p;V n;int blk;f lx;};//k 0 none 1 top 2 side
static bool trace(V o,V d,f px,Hit&h,f bx0,f bx1,V off,f tmax){ // block local = world-off
 o=o-off;f t0=0,t1=tmax;int ax=-1;f lo[3]={bx0,Y0+.02f,ZB},hi[3]={bx1,Y1-.02f,3.2f};f oo[3]={o.x,o.y,o.z},dd[3]={d.x,d.y,d.z};
 for(int k=0;k<3;k++){if(fabsf(dd[k])<1e-7f){if(oo[k]<lo[k]||oo[k]>hi[k])return false;continue;}f a=(lo[k]-oo[k])/dd[k],b=(hi[k]-oo[k])/dd[k];if(a>b)swap(a,b);if(a>t0){t0=a;ax=k;}if(b<t1)t1=b;}
 if(t0>=t1)return false;V e=o+d*t0;
 if(ax==2&&d.z>0){h.t=t0;h.k=2;h.p=e;h.n=V(0,0,-1);return true;}
 f gx=(e.x-X0)/C,gy=(e.y-Y0)/C;
 if(ax==0||ax==1){f z=Z[0].s(gx,gy);if(e.z<z){h.t=t0;h.k=2;h.p=e;h.n=ax==0?V(d.x>0?-1:1,0,0):V(0,d.y>0?-1:1,0);return true;}}
 // coarse tiles
 f t=t0+1e-5f;f gdx=d.x/C,gdy=d.y/C;f hsp=sqrtf(gdx*gdx+gdy*gdy)+1e-9f;f ox=(o.x-X0)/C,oy=(o.y-Y0)/C;
 while(t<t1){f x=ox+gdx*t,y=oy+gdy*t;int a=(int)floorf(x/B),b=(int)floorf(y/B);if(a<0)a=0;if(b<0)b=0;if(a>=mw)a=mw-1;if(b>=mh)b=mh-1;
  f ta=gdx>0?((a+1)*B-ox)/gdx:gdx<0?(a*B-ox)/gdx:1e9f,tb=gdy>0?((b+1)*B-oy)/gdy:gdy<0?(b*B-oy)/gdy:1e9f;f te=min(min(ta,tb),t1)+1e-5f;if(te<=t)te=t+1e-3f;
  f m=mx[b*mw+a];f z0=o.z+d.z*t,z1=o.z+d.z*te;
  if(min(z0,z1)<=m){f ts=t;if(d.z<0&&z0>m)ts=t+(m-z0)/d.z;f st=max(.8f,px*ts/C*.8f)/hsp;f zl=(o.z+d.z*max(t0,ts-st))-Z[0].s(ox+gdx*max(t0,ts-st),oy+gdy*max(t0,ts-st));f tl=max(t0,ts-st);
   for(f s=ts;;s+=st){if(s>te)s=te;f g=o.z+d.z*s-Z[0].s(ox+gdx*s,oy+gdy*s);
    if(g<0){f a0=tl,b0=s,ga=zl,gb=g;for(int i=0;i<4;i++){f c=ga>0?a0+(b0-a0)*ga/(ga-gb):a0;f gc=o.z+d.z*c-Z[0].s(ox+gdx*c,oy+gdy*c);if(gc<0){b0=c;gb=gc;}else{a0=c;ga=gc;}}h.t=b0;h.p=o+d*b0;h.k=1;return true;}
    tl=s;zl=g;if(s>=te)break;}}
  t=te;}
 return false;}
static inline f noise2(f gx,f gy){int x=((int)gx%W+W)%W,y=((int)gy%H+H)%H;return nz[(size_t)y*W+x]/255.f-.5f;}
static V skyc(V d){return mix(V(.10f,.17f,.27f),V(.30f,.45f,.70f),cl(d.z*.5f+.5f))*1.f;}
static V strata(V p,V n,f fp){ // cut faces
 f gx=(p.x-X0)/C,gy=(p.y-Y0)/C;gx=cl(gx,1,W-2);gy=cl(gy,1,H-2);f zs=Z[0].s(gx,gy);size_t i=(size_t)((int)gy)*W+(int)gx;f along=fabsf(n.x)>.5f?p.y:p.x;
 bool sea=land[i]<128;f bed=sea?cl(h0[i]*.22f,-.75f,-.01f):zs;V c;
 f u1=sinkS(sinkU(i))*M[i]/255.f*q.sinkW;f F=Ff[i]*.01f; // 100 km
 f w=.05f*(fb(along*.7f,p.z*1.1f,3,3)-.45f)*2;
 if(sea&&p.z>bed){f k=(0-p.z)/(-bed+1e-3f);c=mix(rgb(70,190,205),rgb(8,52,110),cl(k*1.1f))*1.1f;if(p.z>-.012f-fp*.5f)c=V(.75f,1.,1.05f);return c;}
 f dz=bed-p.z;            // depth below surface
 f al=max(0.f,bl(Af,gx,gy))*.30f*1.25f;           // soil wedge thickness (units)
 // Indian plate top: flat below plain, bends under the front
 f nor=cl((F+.6f)/11.f);f ptop=-.10f-bl(Ab,gx,gy)*.375f-1.9f*nor*nor*(3-2*nor)+w*.35f;f crust=ptop-1.15f;  // plate
 f g1=fb(along*9,p.z*22,1,3)-.45f;
 if(p.z<crust){f k=cl((crust-p.z)/(crust-ZB+1e-3f));f sw=fb(along*.55f+q.plT*.05f,p.z*1.7f+.5f*sinf(along*.5f),q.plT*.10f,4);c=mix(rgb(66,28,26),rgb(216,84,32),cl(powf(k,1.5f)*(.35f+1.15f*sw)));c=c*.8f+rgb(255,130,50)*(.24f*ss(.50f,.68f,sw)*k);}
 else if(p.z<ptop||F<.15f){ // Indian plate
  f v=(p.z-ptop)*7.5f+w*9;f b=.5f+.5f*sinf(v*3.1f+1.7f*sinf(v*1.3f));c=mix(rgb(92,84,86),rgb(142,126,116),b)*(1+.9f*g1);
  if(q.plate>0){f s=along*.42f-q.plT*.42f+fabsf(p.z-(ptop+crust)*.5f)*.50f;s-=floorf(s);f core=ss(.0f,.06f,s)*ss(.36f,.22f,s);f band=ss(.42f,.34f,fabsf(p.z-(ptop+crust)*.5f));f reg=ss(-13.f,-9.f,along)*ss(9.f,5.f,along);c=c+V(1.3f,.62f,.10f)*(core*band*reg*q.plate*1.5f);}
 }else{ // Eurasian crust & folded range
  f v=(p.z+.35f*sinf(F*2.1f)+.12f*sinf(F*5.3f+p.z*3))*8+w*12;f b=.5f+.5f*sinf(v*1.5f);c=mix(rgb(118,78,60),rgb(176,126,94),b)*(1+1.1f*g1);c=mix(c,rgb(112,96,70)*(1+g1),u1*.6f);}
 if(al>.004f&&dz<al){f k=dz/al;f lv=1-q.sed*1.04f;if(k>lv){f v=k*8+w*3;f b=v-floorf(v);V a=mix(rgb(170,114,56),rgb(116,72,34),ss(0,1,b));a=mix(a,rgb(214,172,104),ss(.84f,.97f,b)*.75f);a=a*(1+.7f*(fb(along*30,p.z*60,5,2)-.38f));
   c=a*(1+.30f*q.sedg);c=c+V(1.f,.55f,.14f)*(q.sedg*.05f*(.5f+.5f*sinf(v*6.28f+q.plT*3)));if(q.sed>.01f&&q.sed<.95f)c=c+V(1.8f,.95f,.25f)*(.9f*ss(.09f,.0f,(k-lv)));}else c=rgb(46,38,36)*(1+g1);}
 else if(al>.004f)c=c*(1-.35f*ss(.05f,0,dz-al));
 if(dz<.035f)c=mix(rgb(84,60,36),c,ss(.02f,.035f,dz))*1.f;if(dz<.010f+fp*.6f)c=mix(rgb(104,124,62),rgb(120,112,96),ss(1.2f,2.8f,h0[i]*(1-u1)))*1.3f;
 return c;}
struct S{V c;f z;V n;};
static S shade(V o,V d,f px,const Hit&h){S r;r.z=h.t;r.n=h.n;V p=h.p;f fp=px*h.t; // footprint in units
 f gx=(p.x-X0)/C,gy=(p.y-Y0)/C;V L=q.L;V sun=V(1.f,.90f,.74f)*q.sunI;
 if(h.k==2){V c=strata(p,h.n,fp);f nl=cl(dot(h.n,L));f hz=cl((p.z-ZB)/(0-ZB));V amb=V(.50f,.55f,.66f)*(.45f+.75f*hz);V l=sun*(nl*.62f)+amb*q.amb*1.25f+V(.30f,.26f,.22f);r.c=c*l;
   f lum=c.x-c.z;if(p.z<-1.4f&&lum>.05f)r.c=r.c+c*cl((-1.4f-p.z)*.5f)*.55f;return r;}
 int ix=cl(gx,0,W-1),iy=cl(gy,0,H-1);size_t i=(size_t)iy*W+ix;f cosv=max(.18f,fabsf(d.z));f lod=log2f(max(1.f,fp/C/sqrtf(cosv)*.8f));
 f sh=shad.s(gx*.5f,gy*.5f);f lm=bl(land,gx,gy)/255.f;bool sea=lm<.5f&&Z[0].s(gx,gy)<=.0012f;
 // cloud shadow
 if(q.cloud>0){f k=(1.0f)/max(.2f,L.z);f cs=cdep.s((gx+L.x*k/C)*.2f,(gy+L.y*k/C)*.2f);sh*=mix(1,.38f,1-expf(-cs*1.6f));}
 f sd=bl(ind,gx,gy)-128;sd/=3; // km, + inside
 f inside=ss(-2,2,sd);V c;V n;f fk=fp/C; // km per px
 if(sea){f b=-bl(h0,gx,gy);b=max(0.f,b);V deep=rgb(3,48,92),mid=rgb(8,104,146),sha=rgb(58,176,184);c=mix(sha,mid,ss(0,.16f,b));c=mix(c,deep,ss(.1f,2.8f,b));
  f T=q.flowT;f wx=0,wy=0;f fr=1.f/max(1.f,fk*.35f);for(int k=0;k<3;k++){f s=(k+1)*3.1f;f a=vnoise(p.x*s*2+T*.5f,p.y*s*2,T*.35f+k*9),b1=vnoise(p.x*s*2+5,p.y*s*2-T*.5f,T*.3f+k*7);wx+=(a-.5f)/(k+1);wy+=(b1-.5f)/(k+1);}
  n=norm(V(wx*.10f*fr,wy*.10f*fr,1));V R=d-n*(2*dot(d,n));f fre=.03f+.97f*powf(1-cl(-dot(d,n)),5);V hv=norm(L-d);f sp=powf(cl(dot(n,hv)),220)*3.2f+powf(cl(dot(n,hv)),30)*.10f;
  c=c*(sun*(.55f*sh*cl(L.z))+V(.55f,.62f,.70f)*q.amb*.9f)+skyc(R)*(fre*1.1f)+sun*(sp*sh*.6f);
  f co=ss(9,0,fabsf(lm*255-90)*.12f)*.0f;c=c+V(.35f*co);c=c*mix(1.f,.82f,q.dim);
 }else{
  f e=max(1.f,fk*.9f);int lv=min(4,(int)max(0.f,log2f(e)));f sc=1.f/(1<<lv);f st=(1<<lv);f zx=Z[lv].s(gx*sc+1,gy*sc)-Z[lv].s(gx*sc-1,gy*sc),zy=Z[lv].s(gx*sc,gy*sc+1)-Z[lv].s(gx*sc,gy*sc-1);n=norm(V(-zx/(2*st*C),-zy/(2*st*C),1));
  f u=0;f sk=0;if(M[i]&&q.sink>0){u=sinkU(i);sk=sinkS(u)*bl(M,gx,gy)/255.f*q.sinkW;}
  c=alb.s(lod,gx,gy);f hk=hm[min(lv,6)].s(gx*sc,gy*sc);
  f lum=dot(c,V(.3f,.55f,.15f));c=mix(V(lum),c,1.12f);c=V(max(0.f,c.x),max(0.f,c.y),max(0.f,c.z));c=c*1.38f+V(.012f,.013f,.012f);
  f F=Ff[i];f nn=noise2(gx,gy);
  if(q.snow>0&&hk>3.3f){f th=mix(4.05f,5.75f,ss(90,330,F));f sn=ss(th-.35f,th+.55f,hk+nn*1.1f)*ss(.30f,.62f,n.z+.12f)*bl(M,gx,gy)/255.f*q.snow;c=mix(c,V(.90f,.95f,1.02f),sn*(1-sk));}
  if(sk>0){V lo=low.s(lod,gx,gy)*1.45f;c=mix(c,lo,ss(.15f,.95f,sk));f edge=ss(0,.25f,u)*ss(1.05f,.6f,u);c=mix(c,rgb(128,92,62)*(1+nn),edge*.75f*M[i]/255.f);}
  if(q.dry>0){f w=q.dry*inside*ss(.9f,.3f,hk)*.8f;f lu=dot(c,V(.3f,.55f,.15f));V dr=V(.56f,.40f,.20f)*(lu*1.9f+.12f);f ck=1-.35f*ss(.06f,.0f,fabsf(vnoise(gx*.045f,gy*.045f,4)-.5f))*ss(5,1.5f,fk);c=mix(c,dr*ck,w);}
  if(q.dim>0){f k=(1-inside)*q.dim;f lu=dot(c,V(.3f,.55f,.15f));c=mix(c,mix(V(lu),c,.55f)*.62f,k*.85f);}
  // frost creeping south
  if(q.frostA>0){f s=-F/100.f;if(F>0)s=-2;f arr=s+1.1f*(vnoise(gx*.006f,gy*.006f,2)-.5f)*2+.5f*nn;f fr=ss(0,1.6f,q.frostT-arr)*q.frostA*lm;f cr=.72f+.5f*(vnoise(gx*.11f,gy*.11f,8)*.6f+vnoise(gx*.35f,gy*.35f,9)*.4f);f rim=ss(0,.5f,q.frostT-arr)*ss(1.6f,.4f,q.frostT-arr)*q.frostA*lm;f lu=dot(c,V(.3f,.55f,.15f));c=mix(c,V(.16f,.33f,.62f)*(.25f+2.3f*lu)*cr,cl(fr*.82f));f fl=ss(.72f,1.02f,cr+.35f*nn);c=mix(c,V(.50f,.68f,.90f),fr*fl*mix(.55f,.30f,ss(-1,2,F*.01f)));c=c+V(.18f,.45f,.85f)*rim*.60f;}
  f a1=max(0.f,Z[3].s(gx*.125f,gy*.125f)-p.z),a2=max(0.f,Z[5].s(gx/32,gy/32)-p.z),a3=max(0.f,Z[7].s(gx/128,gy/128)-p.z);f ao=1/(1+3.2f*a1+1.5f*a2+.8f*a3);
  f nl=cl(dot(n,L));V amb=mix(V(.34f,.30f,.27f),V(.50f,.62f,.86f),n.z*.5f+.5f)*(ao*q.amb);V l=sun*(nl*sh*1.0f)+amb+V(.10f,.085f,.06f)*ao*cl(-dot(n,V(L.x,L.y,0))*.6f+.4f);
  c=c*l;
  // rivers
  f d10=bl(rdist,gx,gy);if(d10<250){int id=rid[i];int sy=id>4?id-4:id;f mn=id>4?.42f:1.f;f br=q.r[sy];f aL=ral[i];f k=sy<=3?ss(q.rg[sy]*3100,q.rg[sy]*3100-160,aL):1;
   if(sk>.3f&&sy<=3)k*=1-.45f*ss(.3f,.9f,sk);
   f wd=(3.2f+1.15f*fk)*q.rw*mn*mix(1.f,.52f,q.rdry);f dk=d10*.1f;f co=ss(wd*.5f+.7f*fk+.4f,wd*.5f-.5f*fk,dk);f gl=expf(-dk/(wd*.9f+2*fk));
   if(br>0||q.rdry>0){V wa=rgb(60,190,255);f pu=aL/430.f-q.flowT*.9f;pu-=floorf(pu);pu=powf(1-pu,5);V dryc=rgb(150,112,66);V em=wa*(br*(1.0f+1.6f*pu*q.rtn));if(q.rdry>0&&sy<=3){f bed=ss((3.2f+1.15f*fk)*q.rw*mn*.5f+.6f*fk,(3.2f+1.15f*fk)*q.rw*mn*.5f-.4f*fk,dk);c=mix(c,rgb(222,190,138)*.95f,bed*q.rdry*.92f);}
    f vis=mix(k*min(1.f,br*1.4f),min(1.f,br*4.f),q.rdry*(sy<=3));if(sy<=3)em=mix(em,rgb(12,140,240)*1.15f,q.rdry);c=mix(c,em,co*vis*.95f);c=c+wa*(gl*k*br*.20f*(1-q.rdry*.8f)*(1+pu*q.rtn));}}
  // haze by depth
 }
 // India outline
 if(q.ind>0){f wl=max(1.5f,1.15f*fk);f a=ss(wl+.6f*fk,wl-.6f*fk,fabsf(sd));f g=expf(-fabsf(sd)/(4.2f*fk+1.5f));V go=V(1.7f,1.02f,.28f);f k=q.ind*(sea?.75f:1);c=mix(c,go,a*k*.9f);c=c+go*(g*k*.13f);}
 r.c=c;r.n=n;return r;}
// ---- volumetrics
static inline f covS(f x,f y){f gx=(x-X0)*10,gy=(y-Y0)*10;return mix(c1.s(gx,gy),c2.s(gx,gy),q.cmix)*q.cloud;}
static const f CZ0=.55f,CZ1=1.60f;
static inline f cden(V p,f cov,bool hi){f hh=(p.z-CZ0)/(CZ1-CZ0);if(hh<=0||hh>=1||cov<=.01f)return 0;f T=q.cT;f sx=p.x-T*.55f,sy=p.y-T*.75f;f n=tn(sx*.105f,sy*.105f,p.z*.30f+T*.02f);n=n*.80f+.20f*tn(sx*.33f+.3f,sy*.33f,p.z*.8f-T*.04f);if(hi)n=n*.86f+.14f*tn(sx*.95f+.6f,sy*.95f,p.z*2.1f-T*.05f);f sh=ss(0,.18f,hh)*ss(1.f,.45f,hh);f d=n*1.0f-(1-cov*.86f*(.62f+.38f*sh));d=cl(d*4.2f)*sh;return d;}
static f dustD(V p,f gz){ // collapse dust
 f gx=(p.x-X0)/C,gy=(p.y-Y0)/C;if(gx<1||gy<1||gx>W-2||gy>H-2)return 0;size_t i=(size_t)((int)gy)*W+(int)gx;if(!M[i])return 0;f u=0;for(int k=0;k<4;k++){int xx=cl(gx+(k&1?22:-22),0,W-1),yy=cl(gy+(k&2?22:-22),0,H-1);f v=sinkU((size_t)yy*W+xx);u+=ss(.05f,.7f,v)*ss(3.4f,1.0f,v);}u*=.25f*M[i]/255.f;if(u<=0)return 0;
 f top=.30f+1.0f*u;f hh=(p.z-gz)/top;if(hh>1)return 0;f T=q.flowT;f n=.65f*tn(p.x*.33f,p.y*.33f,p.z*.5f-T*.22f)+.35f*tn(p.x*1.1f,p.y*1.1f+.4f,p.z*1.3f-T*.5f);return cl((n-.38f-.30f*hh)*4.f)*u*(1-hh*.6f);}
static void cloudmap(){cdep.w=700;cdep.h=820;cdep.d.assign(700*820,0);if(q.cloud<=0)return;
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<820;y++)for(int x=0;x<700;x++){f X=X0+(x+.5f)*.05f,Y=Y0+(y+.5f)*.05f;f c=covS(X,Y);if(c<.02f)continue;f s=0;for(int k=0;k<4;k++)s+=cden(V(X,Y,CZ0+(k+.5f)*(CZ1-CZ0)/4),c,false);cdep.d[y*700+x]=s*.5f;}}
static void vol(V o,V d,f tmax,f jit,V&col,f&al){col=V(0);al=0;f T=1;bool cl_=q.cloud>0,du=q.dust>0;if(!cl_&&!du)return;f zt=cl_?CZ1:1.35f,zb=du?0.f:CZ0;if(fabsf(d.z)<1e-5f)return;f a=(zt-o.z)/d.z,b=(zb-o.z)/d.z;if(a>b)swap(a,b);f t0=max(a,0.f),t1=min(b,tmax);
 for(int k=0;k<2;k++){f oo=k?o.y:o.x,dd=k?d.y:d.x,l=k?Y0:X0,h=k?Y1:X1;if(fabsf(dd)<1e-6f)continue;f A=(l-oo)/dd,B_=(h-oo)/dd;if(A>B_)swap(A,B_);t0=max(t0,A);t1=min(t1,B_);}
 if(t1<=t0)return;int n=min(56,max(10,(int)((t1-t0)/.075f)));f st=(t1-t0)/n;V L=q.L;f ph=.55f+.75f*powf(cl(dot(d,L)*.5f+.5f),3);V sun=V(1.f,.93f,.82f)*q.sunI;
 for(int i=0;i<n&&T>.02f;i++){V p=o+d*(t0+(i+jit)*st);
  if(cl_){f cv=covS(p.x,p.y);if(cv>.02f){f de=cden(p,cv,true);if(de>.003f){f tau=0;for(int k=1;k<=3;k++){V s=p+L*(.11f*k*k*.6f);tau+=cden(s,covS(s.x,s.y),false)*.17f*k;}f lt=expf(-tau*7.f)*.85f+.15f*expf(-tau*1.6f);f hh=(p.z-CZ0)/(CZ1-CZ0);V c=sun*(lt*ph*.95f)+mix(V(.13f,.17f,.25f),V(.46f,.56f,.72f),hh)*q.amb*.72f;f a_=1-expf(-de*st*13.f);col=col+c*(T*a_);T*=1-a_;}}}
  if(du&&p.z<1.35f){f gx=(p.x-X0)/C,gy=(p.y-Y0)/C;f gz=Z[4].s(gx/16,gy/16);f de=dustD(p,min(gz,.5f))*q.dust;if(de>.003f){V c=V(.62f,.50f,.38f)*(sun*(.42f+.3f*ph)+V(.35f,.40f,.5f)*q.amb*.8f);f a_=1-expf(-de*st*4.6f);c=c*(.45f+.75f*cl((p.z-gz)*1.5f));col=col+c*(T*a_);T*=1-a_;}}}
 al=1-T;}
// ---- ribbons
struct Set{int n,k;vector<f>x;f al,T,wid,len;V c;};
int main(int ac,char**av){ // relief params.txt W H f0 f1 step paths.bin <- | prefix>
 int w=atoi(av[2]),hh=atoi(av[3]),f0=atoi(av[4]),f1=atoi(av[5]),fs=atoi(av[6]);string pre=av[8];const char*lst=ac>9?av[9]:0;
 {ifstream in(av[1]);string l,t;getline(in,l);stringstream s(l);int k=0;while(s>>t)PI[t]=k++;while(getline(in,l)){stringstream r(l);vector<f>v;f x;while(r>>x)v.push_back(x);if((int)v.size()==k)PF.push_back(v);}}
 size_t N=(size_t)W*H;h0=rd<f>("data/hs.f32",N);Hs=rd<f>("data/Hs.f32",N);Ff=rd<f>("data/F.f32",N);Af=rd<f>("data/A.f32",N);Ab=rd<f>("data/Ab.f32",N);M=rd<u8>("data/M.u8",N);ind=rd<u8>("data/ind.u8",N);land=rd<u8>("data/land.u8",N);rdist=rd<u8>("data/rd.u8",N);rid=rd<u8>("data/rid.u8",N);nz=rd<u8>("data/nz.u8",N);ordr=rd<uint16_t>("data/order.u16",N);ral=rd<uint16_t>("data/ral.u16",N);alb.load("data/alb.u8");low.load("data/low.u8");
 c1.w=c2.w=350;c1.h=c2.h=410;c1.d=rd<f>("data/c1.f32",350*410);c2.d=rd<f>("data/c2.f32",350*410);hm[0].w=W;hm[0].h=H;hm[0].d=h0;for(int l=1;l<7;l++)half(hm[l-1],hm[l]);mk3();
 vector<Set>sets;{FILE*g=fopen(av[7],"rb");int m;if(g&&fread(&m,4,1,g)==1)for(int i=0;i<m;i++){Set s;f c[3];if(fread(&s.n,4,1,g)!=1)break;(void)!fread(&s.k,4,1,g);(void)!fread(c,4,3,g);(void)!fread(&s.wid,4,1,g);(void)!fread(&s.len,4,1,g);s.c=V(c[0],c[1],c[2]);s.x.resize((size_t)s.n*(s.k*3+2));(void)!fread(s.x.data(),4,s.x.size(),g);sets.push_back(s);}if(g)fclose(g);}
 vector<int>fl;if(lst){stringstream s(lst);string t;while(getline(s,t,','))fl.push_back(atoi(t.c_str()));}else for(int i=f0;i<f1;i+=fs)fl.push_back(i);
 vector<V>im(w*hh),tmp(w*hh),nr(w*hh);vector<f>zb(w*hh);vector<u8>out(w*hh*3);int vw=w/2,vh=hh/2;vector<V>vc(vw*vh);vector<f>va(vw*vh);
 auto getcam=[&](int fr,V&o,V&F,V&R,V&U,f&tf){P=&PF[min((size_t)max(0,fr),PF.size()-1)];o=V(p("cx"),p("cy"),p("cz"));V t(p("tx"),p("ty"),p("tz"));F=norm(t-o);R=norm(cross(F,V(0,0,1)));U=cross(R,F);tf=tanf(p("fov")*.5f*M_PI/180);};
 for(int fr:fl){double tt=omp_get_wtime();V o2,F2,R2,U2,o,F,R,U;f tf2,tf;getcam(fr+1<(int)PF.size()?fr+1:fr,o2,F2,R2,U2,tf2);getcam(fr,o,F,R,U,tf);
  q.sink=p("sink");q.sinkW=p("sinkw");q.dust=p("dust");q.snow=p("snow");q.frostT=p("frostT");q.frostA=p("frostA");q.dry=p("dry");q.cloud=p("cloud");q.cmix=p("cmix");q.cT=p("cT");q.rain=p("rain");q.r[0]=0;q.r[1]=p("r1");q.r[2]=p("r2");q.r[3]=p("r3");q.r[4]=p("r4");q.rg[1]=p("g1");q.rg[2]=p("g2");q.rg[3]=p("g3");q.rw=p("rw");q.rdry=p("rdry");q.rtn=p("pulse");q.flowT=p("flowT");q.ex=p("ex");q.sed=p("sed");q.sedg=p("sedg");q.plate=p("plate");q.plT=p("plT");q.ind=p("ind");q.dim=p("dim");q.cut=p("cut");q.ao=p("aon");q.ax=p("ax");q.ay=p("ay");q.az=p("az");q.sunI=p("sunI");q.amb=p("amb");q.haze=p("haze");
  f az=p("sunaz")*M_PI/180,el=p("sunel")*M_PI/180;q.L=V(sinf(az)*cosf(el),cosf(az)*cosf(el),sinf(el));q.tel=tanf(el);f shx=p("shx"),shy=p("shy");
  field();cloudmap();f asp=(f)w/hh;f px=2*tf/hh; // fov is vertical
  auto dirv=[&](f sx,f sy){return norm(F+R*(sx*tf*asp)+U*(sy*tf));};
  auto bg=[&](f sx,f sy){f r=sqrtf(sx*sx*.55f+(sy-.05f)*(sy-.05f));V c=mix(V(.040f,.085f,.150f),V(.004f,.009f,.022f),ss(.0f,1.25f,r));return c;};
  auto one=[&](f sx,f sy,f&z,V&n)->V{V d=dirv(sx+shx,sy+shy);Hit h,b;h.k=0;h.t=1e9f;bool cutm=q.ao>0;V off;bool g;
   if(!cutm){g=trace(o,d,px,h,X0+.02f,X1-.02f,V(0),1e9f);h.blk=0;}
   else{g=trace(o,d,px,h,q.cut,X1-.02f,V(0),1e9f);if(q.ao>.5f&&q.ao<1.5f){b.t=1e9f;V of(q.ax,q.ay,q.az);if(trace(o,d,px,b,X0+.02f,q.cut,of,h.k?h.t:1e9f)){h=b;g=true;}}}
   if(!g){z=1e9f;n=V(0);return bg(sx,sy);}
   S s=shade(o,d,px,h);z=h.t;n=s.n;f hz=1-expf(-max(0.f,h.t-q.haze)*.010f);return mix(s.c,V(.10f,.17f,.27f),q.haze>0?hz:0);};
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<hh;y++)for(int x=0;x<w;x++){int i=y*w+x;im[i]=one((x+.5f)/w*2-1,1-(y+.5f)/hh*2,zb[i],nr[i]);}
  // adaptive AA
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<hh;y++)for(int x=0;x<w;x++){int i=y*w+x;tmp[i]=im[i];if(!x||!y||x==w-1||y==hh-1)continue;f e=0;int nb[4]={i-1,i+1,i-w,i+w};auto lu=[&](int k){V c=im[k];return sqrtf(max(0.f,.3f*c.x+.55f*c.y+.15f*c.z));};f l=lu(i);bool ed=false;for(int k:nb){e=max(e,fabsf(lu(k)-l));f dz=fabsf(1/zb[k]-1/zb[i])*zb[i];if(dz>.006f||(zb[k]>1e8f)!=(zb[i]>1e8f))ed=true;}
   if(e>.055f||ed){V a=im[i];static const f ox[4]={-.375f,.125f,.375f,-.125f},oy[4]={-.125f,-.375f,.125f,.375f};auto tm=[](V c){f m=1/(1+max(c.x,max(c.y,c.z)));return c*m;};a=tm(a)*.0f;for(int k=0;k<4;k++){f z;V n;V c=one((x+.5f+ox[k])/w*2-1,1-(y+.5f+oy[k])/hh*2,z,n);a=a+tm(c)*.25f;}f m=1/(1-min(.98f,max(a.x,max(a.y,a.z))));tmp[i]=a*m;}}
  im.swap(tmp);
  // volume at half res
  if(q.cloud>0||q.dust>0){
   #pragma omp parallel for schedule(dynamic,8)
   for(int y=0;y<vh;y++)for(int x=0;x<vw;x++){f z=zb[(y*2)*w+x*2];f sx=(x+.5f)/vw*2-1,sy=1-(y+.5f)/vh*2;f j=fmodf(52.9829189f*fmodf(.06711056f*x+.00583715f*y,1.f),1.f);vol(o,dirv(sx+shx,sy+shy),min(z,80.f),j,vc[y*vw+x],va[y*vw+x]);}
   // small blur to hide the dither
   for(int ps=0;ps<2;ps++){vector<V>c2_(vc);vector<f>a2(va);int dx=ps?0:1,dy=ps?1:0;
    #pragma omp parallel for
    for(int y=2;y<vh-2;y++)for(int x=2;x<vw-2;x++){int i=y*vw+x;f z=zb[(y*2)*w+x*2];V s=c2_[i]*.36f;f a=a2[i]*.36f,ww=.36f;for(int k=-2;k<=2;k++){if(!k)continue;int j=i+k*dx+k*dy*vw;f zz=zb[((y+k*dy)*2)*w+(x+k*dx)*2];f g=(abs(k)==1?.24f:.08f)*(fabsf(zz-z)<.03f*z?1:.02f);s=s+c2_[j]*g;a+=a2[j]*g;ww+=g;}vc[i]=s*(1/ww);va[i]=a/ww;}}
   #pragma omp parallel for
   for(int y=0;y<hh;y++)for(int x=0;x<w;x++){f fx=cl((x+.5f)/2-.5f,0,vw-1.001f),fy=cl((y+.5f)/2-.5f,0,vh-1.001f);int a=fx,b=fy;f u=fx-a,v=fy-b;f z=zb[y*w+x];V c(0);f al=0,ww=1e-5f;for(int k=0;k<4;k++){int xx=a+(k&1),yy=b+(k>>1);f g=((k&1)?u:1-u)*((k>>1)?v:1-v)+1e-4f;f zz=zb[(yy*2)*w+xx*2];if(fabsf(zz-z)>.04f*z)g*=.01f;c=c+vc[yy*vw+xx]*g;al+=va[yy*vw+xx]*g;ww+=g;}int i=y*w+x;im[i]=im[i]*(1-al/ww)+c*(1/ww);}
  }
  // ribbons, grains, rain (additive, depth tested)
  auto proj=[&](V a,f&X,f&Y,f&z){V r=a-o;z=dot(r,F);if(z<.05f)return false;X=(dot(r,R)/z/(tf*asp)-shx)*.5f*w+.5f*w;Y=.5f*hh-(dot(r,U)/z/tf-shy)*.5f*hh;return X>-20&&Y>-20&&X<w+20&&Y<hh+20;};
  auto splat=[&](f X,f Y,f z,f rad,V c){int r=ceilf(rad*2.2f);int xi=X,yi=Y;f k=1/(rad*rad);for(int y=max(0,yi-r);y<=min(hh-1,yi+r);y++)for(int x=max(0,xi-r);x<=min(w-1,xi+r);x++){int i=y*w+x;if(zb[i]*dot(dirv((x+.5f)/w*2-1+shx,1-(y+.5f)/hh*2+shy),F)<z-.03f)continue;f dx=x+.5f-X,dy=y+.5f-Y;f g=expf(-(dx*dx+dy*dy)*k);im[i]=im[i]+c*g;}};
  for(size_t s=0;s<sets.size();s++){Set&S_=sets[s];char nm[16];snprintf(nm,16,"s%da",(int)s);f al=p(nm);snprintf(nm,16,"s%dt",(int)s);f T=p(nm);if(al<=.003f)continue;int st=S_.k*3+2;
   for(int i=0;i<S_.n;i++){const f*x=&S_.x[(size_t)i*st];f ph=x[S_.k*3],sp=x[S_.k*3+1];f hd=ph+T*sp;hd-=floorf(hd);hd=hd*(1+S_.len);f fade=1;
    f pX=0,pY=0;bool have=false;const int SN=70;
    for(int j=0;j<SN;j++){f u=hd-S_.len*(1-(j+.5f)/SN);if(u<0||u>=1){have=false;continue;}f v=u*(S_.k-1);int a=min(S_.k-2,(int)v);f b=v-a;V w3(mix(x[a*3],x[a*3+3],b),mix(x[a*3+1],x[a*3+4],b),0);f gx=(w3.x-X0)/C,gy=(w3.y-Y0)/C;if(gx<2||gy<2||gx>W-3||gy>H-3){have=false;continue;}if(q.ao>0&&w3.x<q.cut){have=false;continue;}w3.z=Z[3].s(gx*.125f,gy*.125f)+mix(x[a*3+2],x[a*3+5],b);f X,Y,z;if(!proj(w3,X,Y,z)){have=false;continue;}
     f k=(j+.5f)/SN;f br=k*k*ss(1.f,.93f,k)*ss(0,.12f,u)*ss(1.f,.82f,u)*al*fade;f rad=max(.75f,S_.wid*(.45f+.55f*k)/(z*px));f dl=1;if(have){dl=hypotf(X-pX,Y-pY);int m=min(24,max(1,(int)(dl/(rad*.8f))));for(int e=1;e<=m;e++){f t=(f)e/m;splat(mix(pX,X,t),mix(pY,Y,t),z,rad,S_.c*(br*.55f*min(1.f,dl/(rad*.8f))));}}pX=X;pY=Y;have=true;}}}
  if(q.rain>0){f T=q.flowT;for(int i=0;i<14000;i++){f rx=-11+vn(i,1,5)*17,ry=-17+vn(i,2,6)*32;f c=cdep.s((rx-X0)*20,(ry-Y0)*20);if(c<.16f)continue;if(q.ao>0&&rx<q.cut)continue;f gx=(rx-X0)/C,gy=(ry-Y0)/C;f gz=Z[2].s(gx*.25f,gy*.25f);f u=vn(i,3,7)+T*(1.5f+.6f*vn(i,4,8));u-=floorf(u);f zt=mix(CZ0+.15f,gz,u);if(zt<gz)continue;f X,Y,z,Xa,Ya,za;if(!proj(V(rx,ry,zt),X,Y,z)||!proj(V(rx+.012f,ry+.02f,zt+.11f),Xa,Ya,za))continue;f rad=max(.7f,.0042f/(z*px));int m=max(2,(int)(hypotf(Xa-X,Ya-Y)/rad));for(int e=0;e<m;e++){f t=(f)e/m;splat(mix(X,Xa,t),mix(Y,Ya,t),z,rad,V(.50f,.72f,1.f)*(.16f*q.rain*min(1.f,c)*(1-t*.8f)));}}}
  // camera motion blur
  f mb=p("mb");if(mb>0){auto rep=[&](f sx,f sy,f z,f&X,f&Y){V d=dirv(sx+shx,sy+shy);V a=o+d*min(z,60.f);V r=a-o2;f zz=dot(r,F2);X=(dot(r,R2)/zz/(tf2*asp)-shx);Y=(dot(r,U2)/zz/tf2-shy);};
   #pragma omp parallel for schedule(dynamic,16)
   for(int y=0;y<hh;y++)for(int x=0;x<w;x++){int i=y*w+x;f sx=(x+.5f)/w*2-1,sy=1-(y+.5f)/hh*2,X,Y;rep(sx,sy,zb[i],X,Y);f vx=(X-sx)*.5f*w*mb,vy=-(Y-sy)*.5f*hh*mb;f l=hypotf(vx,vy);if(l<1.2f){tmp[i]=im[i];continue;}if(l>70){vx*=70/l;vy*=70/l;l=70;}int n=min(24,(int)(l/1.5f)+2);V s(0);for(int k=0;k<n;k++){f t=(k+.5f)/n-.5f;int xx=cl(x+vx*t+.5f,0,w-1),yy=cl(y+vy*t+.5f,0,hh-1);V c=im[yy*w+xx];f m=max(c.x,max(c.y,c.z));if(m>4)c=c*(4/m);s=s+c;}tmp[i]=s*(1.f/n);}
   im.swap(tmp);}
  // bloom + tilt-shift: quarter-size blurs
  int qw=w/4,qh=hh/4;auto down=[&](f th){vector<V>b(qw*qh);
   #pragma omp parallel for
   for(int y=0;y<qh;y++)for(int x=0;x<qw;x++){V s(0);for(int k=0;k<16;k++){V c=im[(y*4+(k>>2))*w+x*4+(k&3)];f m=max(c.x,max(c.y,c.z));f g=th>0?max(0.f,m-th)/(m+1e-4f):1;c=c*g;f mm=max(c.x,max(c.y,c.z));if(mm>3)c=c*(3/mm);s=s+c;}b[y*qw+x]=s*(1/16.f);}return b;};
  auto blur=[&](vector<V>&b,f sg){int r=ceilf(sg*2.5f);vector<f>k(r+1);f s=0;for(int i=0;i<=r;i++){k[i]=expf(-.5f*i*i/(sg*sg));s+=i?2*k[i]:k[i];}for(f&v:k)v/=s;vector<V>t(b.size());
   #pragma omp parallel for
   for(int y=0;y<qh;y++)for(int x=0;x<qw;x++){V a(0);for(int i=-r;i<=r;i++)a=a+b[y*qw+min(qw-1,max(0,x+i))]*k[abs(i)];t[y*qw+x]=a;}
   #pragma omp parallel for
   for(int y=0;y<qh;y++)for(int x=0;x<qw;x++){V a(0);for(int i=-r;i<=r;i++)a=a+t[min(qh-1,max(0,y+i))*qw+x]*k[abs(i)];b[y*qw+x]=a;}};
  auto up=[&](const vector<V>&b,int x,int y){f fx=cl((x+.5f)/4-.5f,0,qw-1.001f),fy=cl((y+.5f)/4-.5f,0,qh-1.001f);int a=fx,c=fy;f u=fx-a,v=fy-c;return (b[c*qw+a]*(1-u)+b[c*qw+a+1]*u)*(1-v)+(b[(c+1)*qw+a]*(1-u)+b[(c+1)*qw+a+1]*u)*v;};
  f ksc=w/1080.f;vector<V>b1=down(.75f),b2=b1,d1=down(0),d2=d1;blur(b1,3*ksc);blur(b2,16*ksc);blur(d1,max(.5f,.9f*ksc));blur(d2,max(.7f,2.4f*ksc));
  f dz=p("dofz"),dk=p("dofk"),ex=p("expo"),fade=p("fade");
  #pragma omp parallel for
  for(int y=0;y<hh;y++)for(int x=0;x<w;x++){int i=y*w+x;V c=im[i];if(dk>0){f co=zb[i]>1e8f?0:cl(fabsf(zb[i]-dz)/dz*dk-.12f);if(co>0){V a=up(d1,x,y),b=up(d2,x,y);c=co<.5f?mix(c,a,co*2):mix(a,b,co*2-1);}}
   c=c+up(b1,x,y)*.42f+up(b2,x,y)*.38f;f sx=(x+.5f)/w*2-1,sy=(y+.5f)/hh*2-1;f vg=1-.30f*ss(.55f,1.5f,sqrtf(sx*sx*.8f+sy*sy*.8f));c=c*(ex*vg*fade);
   auto ac=[](f v){v=max(0.f,v);return cl((v*(2.51f*v+.03f))/(v*(2.43f*v+.59f)+.14f));};V m(ac(c.x*.82f),ac(c.y*.82f),ac(c.z*.82f));f g=(vn(x,y,fr)-.5f)*.012f;f v[3]={m.x,m.y,m.z};for(int k=0;k<3;k++)out[3*i+k]=(u8)(cl(powf(v[k],1/2.2f)+g)*255+.5f);}
  if(pre=="-"){fwrite(out.data(),1,out.size(),stdout);fflush(stdout);}else{char b[256];snprintf(b,256,"%s%05d.ppm",pre.c_str(),fr);FILE*g=fopen(b,"wb");fprintf(g,"P6\n%d %d\n255\n",w,hh);fwrite(out.data(),1,out.size(),g);fclose(g);}
  fprintf(stderr,"%d %.2fs\n",fr,omp_get_wtime()-tt);}
}
