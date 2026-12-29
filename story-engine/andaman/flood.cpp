// rising-sea renderer. g++ -Ofast -march=native -shared -fPIC -o src/flood.so src/flood.cpp
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <string>
#include <algorithm>
using namespace std;typedef unsigned char u8;
static int TW,TH;static const int NN=1024,CS=32;static vector<u8> M[5],B;static int mw[5],mh[5];static vector<float> G,NZ,CM;static float ZM;static float LA,LB,LC,BS=.25f,WS=.45f;
static inline float fz(float h){return h<=0?0:LA*(1-expf(-h/LB))+LC*h;}
template<class T> static void rd(string p,vector<T>&v,size_t n){v.resize(n);FILE*f=fopen(p.c_str(),"rb");if(!f||fread(v.data(),sizeof(T),n,f)!=n){fprintf(stderr,"read %s\n",p.c_str());exit(1);}fclose(f);}
static vector<unsigned char> MK,ZT,OV,VM;static float VN=0,DR=0,HMIN=-4500;static vector<float> CH2;
extern "C" void init(const char*dir,int w,int h,float la,float lb,float lc,float bs,float ws){BS=bs;WS=ws;TW=w;TH=h;LA=la;LB=lb;LC=lc;string d(dir);size_t n=(size_t)TW*TH;rd(d+"/alb.u8",M[0],n*4);rd(d+"/g.f32",G,n*2);rd(d+"/b.u8",B,n);MK=vector<unsigned char>();{FILE*q=fopen((d+"/ind.u8").c_str(),"rb");if(q){MK.resize(n);if(fread(MK.data(),1,n,q)!=n)MK.clear();fclose(q);}}rd("data/noise.f32",NZ,(size_t)NN*NN*3);mw[0]=TW;mh[0]=TH;
  for(int l=1;l<5;l++){mw[l]=mw[l-1]/2;mh[l]=mh[l-1]/2;M[l].resize((size_t)mw[l]*mh[l]*4);for(int y=0;y<mh[l];y++)for(int x=0;x<mw[l];x++)for(int c=0;c<4;c++){const u8*a=&M[l-1][((size_t)(2*y)*mw[l-1]+2*x)*4+c];M[l][((size_t)y*mw[l]+x)*4+c]=(a[0]+a[4]+a[mw[l-1]*4]+a[mw[l-1]*4+4]+2)>>2;}}
  int cw=TW/CS,ch=TH/CS;CM.assign((size_t)cw*ch,0);ZM=0;for(int y=0;y<TH;y++)for(int x=0;x<TW;x++){float v=fz(G[((size_t)y*TW+x)*2])+B[(size_t)y*TW+x]*BS;ZM=max(ZM,v);for(int j=max(0,(y-1)/CS);j<=min(ch-1,(y+1)/CS);j++)for(int i=max(0,(x-1)/CS);i<=min(cw-1,(x+1)/CS);i++){float&m=CM[(size_t)j*cw+i];if(v>m)m=v;}}}
static bool rdo(const char*p,vector<unsigned char>&v,size_t n){v.clear();if(!p||!*p)return false;FILE*f=fopen(p,"rb");if(!f)return false;v.resize(n);bool ok=fread(v.data(),1,n,f)==n;fclose(f);if(!ok)v.clear();return ok;}
extern "C" void layers(const char*zt,const char*ov,const char*vm){size_t n=(size_t)TW*TH;if(!rdo(zt,ZT,n))ZT.clear();if(!rdo(ov,OV,n*4))OV.clear();if(!rdo(vm,VM,n))VM.clear();
  int cw=TW/CS,ch=TH/CS;CH2.assign((size_t)cw*ch,-1e9f);for(int y=0;y<TH;y++)for(int x=0;x<TW;x++){float v=G[((size_t)y*TW+x)*2];for(int j=max(0,(y-1)/CS);j<=min(ch-1,(y+1)/CS);j++)for(int i=max(0,(x-1)/CS);i<=min(cw-1,(x+1)/CS);i++){float&m=CH2[(size_t)j*cw+i];if(v>m)m=v;}}}
static inline float ch1(const vector<unsigned char>&V,float x,float y){x=min(max(x,0.f),TW-1.01f);y=min(max(y,0.f),TH-1.01f);int i=x,j=y;float a=x-i,b=y-j;const u8*p=&V[(size_t)j*TW+i],*q=p+TW;return (p[0]*(1-a)+p[1]*a)*(1-b)+(q[0]*(1-a)+q[1]*a)*b;}
static inline float gz_(float h){return h>0?fz(h):DR>0?DR*max(h,HMIN):0;}
extern "C" float ground(float x,float y){int i=min(max((int)x,0),TW-1),j=min(max((int)y,0),TH-1);return fz(G[((size_t)j*TW+i)*2]);}
extern "C" float elev(float h){return fz(h);}
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static inline void geo(float x,float y,float&h,float&E){x=min(max(x,0.f),TW-1.01f);y=min(max(y,0.f),TH-1.01f);int i=x,j=y;float a=x-i,b=y-j;const float*p=&G[((size_t)j*TW+i)*2],*q=p+TW*2;float w0=(1-a)*(1-b),w1=a*(1-b),w2=(1-a)*b,w3=a*b;h=p[0]*w0+p[2]*w1+q[0]*w2+q[2]*w3;E=p[1]*w0+p[3]*w1+q[1]*w2+q[3]*w3;if(VN>0&&!VM.empty()){float m=ch1(VM,x,y)*(1.f/255);if(m>0){h-=VN*m*1500;if(h<=0)E=0;}}}
static inline float bld(float x,float y){int i=(int)(x+.5f),j=(int)(y+.5f);if(i<0||j<0||i>=TW||j>=TH)return 0;return B[(size_t)j*TW+i]*BS;}
static inline void alb(float x,float y,int l,float*o){float s=1.f/(1<<l);x=min(max((x+.5f)*s-.5f,0.f),mw[l]-1.01f);y=min(max((y+.5f)*s-.5f,0.f),mh[l]-1.01f);int i=x,j=y;float a=x-i,b=y-j;const u8*p=&M[l][((size_t)j*mw[l]+i)*4],*q=p+mw[l]*4;for(int c=0;c<4;c++)o[c]=((p[c]*(1-a)+p[c+4]*a)*(1-b)+(q[c]*(1-a)+q[c+4]*a)*b)*(1.f/255);}
static inline float nz(float x,float y,int c){x-=floorf(x/NN)*NN;y-=floorf(y/NN)*NN;int i=(int)x&1023,j=(int)y&1023,i1=(i+1)&1023,j1=(j+1)&1023;float a=x-floorf(x),b=y-floorf(y);const float*N=NZ.data();return (N[(j*NN+i)*3+c]*(1-a)+N[(j*NN+i1)*3+c]*a)*(1-b)+(N[(j1*NN+i)*3+c]*(1-a)+N[(j1*NN+i1)*3+c]*a)*b;}
struct P{float cx,cy,cz,fx,fy,fz,rx,ry,rz,ux,uy,uz,f,t,sx,sy,sz,L,cloud,cz0,fog,line,ghost,spec,wave,lum,rock,foam,scale,warm,hl,see,vn,dr,za,zt,zr,zg,zb,ova,bright;};
extern "C" void frame(const float*pp,int W,int H,u8*out){
  const P&p=*(const P*)pp;const float hor[3]={.36f,.215f,.105f},zen[3]={.095f,.050f,.028f};VN=p.vn;DR=p.dr;const bool dm=DR>0;float WZ=(dm&&p.L<0)?DR*p.L:fz(p.L);int cw=TW/CS,ch=TH/CS;float zm=max(ZM,WZ+.5f);
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    float a=(x+.5f-W*.5f)/p.f,b=(H*.5f-y-.5f)/p.f,dx=p.fx+p.rx*a+p.ux*b,dy=p.fy+p.ry*a+p.uy*b,dz=p.fz+p.rz*a+p.uz*b,L=1/sqrtf(dx*dx+dy*dy+dz*dz);dx*=L;dy*=L;dz*=L;float c[3],sky[3];
    {float e=ss(-.01f,.42f,dz);for(int k=0;k<3;k++)sky[k]=hor[k]*(1-e)+zen[k]*e;}
    auto solid=[&](int kind,float X,float Y,float z,float h,float E,float fp,const float*A,float*c){
      if(kind==2){ // building wall with lit windows
        float ex=X+.5f-floorf(X+.5f),ey=Y+.5f-floorf(Y+.5f);float bx=min(ex,1-ex),by=min(ey,1-ey);float q=bld(X,Y);bool xf=fabsf(bld(X+.7f,Y)-bld(X-.7f,Y))>fabsf(bld(X,Y+.7f)-bld(X,Y-.7f));(void)bx;(void)by;(void)q;float sgn=xf?(bld(X+.7f,Y)>bld(X-.7f,Y)?-1.f:1.f):(bld(X,Y+.7f)>bld(X,Y-.7f)?-1.f:1.f);float lam=xf?sgn*p.sx:sgn*p.sy;float br=.50f+.62f*max(0.f,lam)+.10f*(xf?1:0);
        float zz=z*WS,uu=(xf?Y:X)*WS*1.15f;float id=nz(floorf((X+(xf?-sgn:0)*1.2f)/9)*71.3f,floorf((Y+(xf?0:-sgn)*1.2f)/9)*53.7f,1);bool win=(zz-floorf(zz)>.36f&&uu-floorf(uu)>.30f);float rn=nz(floorf(uu)*37.7f+id*900,floorf(zz)*53.3f+id*500,1);float tone[3]={.62f+.30f*id,.60f+.22f*id,.66f-.05f*id};float gl[3]={.62f,.44f,.26f};float px=fp*WS;float wv=win?1.f:0.f;float mixw=ss(.30f,.75f,px);wv=wv*(1-mixw)+.45f*mixw;bool lit=rn>.66f&&px<.6f;float wc[3];for(int k=0;k<3;k++){static const float lt[3]={.50f,.86f,1.05f};wc[k]=lit?lt[k]/br*.9f:gl[k];c[k]=(tone[k]*(1-wv)+wc[k]*wv)*br;}
        if(p.L>.2f&&z<WZ+2.2f){float w=1-ss(0.f,2.2f,z-WZ);for(int k=0;k<3;k++)c[k]=c[k]*(1-w*.55f)+.95f*w*.55f;}
      }else if(kind==3){ // rock pillar
        float n=nz(X*2.3f+Y*1.7f,z*3.1f,2),st=.5f+.5f*sinf(z*.55f+n*5);float r[3]={.20f+.12f*st,.27f+.17f*st,.36f+.24f*st};float sd=.62f+.55f*nz(X*4.1f,Y*4.1f+z,1);for(int k=0;k<3;k++)c[k]=r[k]*sd;
      }else{for(int k=0;k<3;k++)c[k]=A[k]*p.lum;
        float ed=E-p.L;if(!dm&&p.L>.3f&&ed<3.2f&&ed>=0&&bld(X,Y)<=0){float wt=1-ss(0.f,3.2f,ed);for(int k=0;k<3;k++)c[k]*=1-.40f*wt;} // wet edge
        if(p.line>0&&bld(X,Y)<=0){float g=A[3]*p.line;static const float gd[3]={.30f,.80f,1.f};for(int k=0;k<3;k++)c[k]=c[k]*(1-g*.8f)+gd[k]*g*1.02f;}}
    };
    float T=1e9;bool hit=false;float X=0,Y=0,z=0,h=0,E=0;int kind=0; // 0 ground 1 water 2 wall
    if(dz<-1e-4f||(LA<=0&&p.cz<ZM)){float t1=dz<-1e-4f?((dm?DR*HMIN:0)-p.cz)/dz:min(6000.f,(zm-p.cz)/max(dz,1e-4f)),t=dz<-1e-4f?max(0.f,(zm-p.cz)/dz):0.f;float hx=sqrtf(dx*dx+dy*dy)+1e-6f;
      if(t1<90000){float tp=t;int it=0;
        while(t<t1&&it++<1400){float qx=p.cx+dx*t,qy=p.cy+dy*t,qz=p.cz+dz*t;
          if(qx<0||qy<0||qx>=cw*CS||qy>=ch*CS){if(qz<=WZ&&(WZ>0||dm)&&dz<0){hit=true;kind=1;break;}t+=CS*.5f/hx;tp=t;continue;}
          int ci=qx/CS,cj=qy/CS;float mx=dm?max(gz_(CH2[(size_t)cj*cw+ci]),WZ):max(CM[(size_t)cj*cw+ci],WZ);
          float ex=dx>0?((ci+1)*CS-qx)/dx:dx<0?(ci*CS-qx)/dx:1e9f,ey=dy>0?((cj+1)*CS-qy)/dy:dy<0?(cj*CS-qy)/dy:1e9f;float te=min(ex,ey)+.02f;
          if(qz+dz*te>mx){t+=te;tp=t;continue;}
          float hh,EE;geo(qx,qy,hh,EE);float bb=bld(qx,qy),g=gz_(hh)+bb;bool wet=dm?hh<p.L:EE<p.L;float s=wet?max(g,WZ):g;
          if(qz<=s){float lo=tp,hi=t;for(int k=0;k<6;k++){float m=(lo+hi)*.5f;float mx_=p.cx+dx*m,my=p.cy+dy*m;geo(mx_,my,hh,EE);float gg=gz_(hh)+bld(mx_,my);float s2=(dm?hh<p.L:EE<p.L)?max(gg,WZ):gg;if(p.cz+dz*m<=s2)hi=m;else lo=m;}t=hi;hit=true;break;}
          tp=t;float st=min(5.f/hx,(qz-s)*.6f/(-dz+.5f*hx));t+=max((bb>0||mx>g+3?.45f:1.0f)/hx,st);}
        if(!hit&&dz<-1e-4f){t=t1;hit=true;}if(hit){T=t;X=p.cx+dx*t;Y=p.cy+dy*t;z=p.cz+dz*t;geo(X,Y,h,E);float bb=bld(X,Y),g=gz_(h)+bb;bool in=X>=0&&Y>=0&&X<TW&&Y<TH;if(!in){if(LA>0)h=-3000;else{h=min(h,-1.f);}E=0;g=0;bb=0;}
        if(!in||(dm?(h<p.L&&g<WZ+.02f):((E<p.L&&g<WZ+.02f)||(h<=0&&bb<=0))))kind=1;else if(bb>0&&z<g-.7f)kind=2;else if(bb<=0&&p.rock<=0){float q=max(max(bld(X+.8f,Y),bld(X-.8f,Y)),max(bld(X,Y+.8f),bld(X,Y-.8f)));if(q>0&&z>g+.6f)kind=2;}else if(p.rock>0&&z<g-1.5f)kind=3;}}}
    if(!hit){for(int k=0;k<3;k++)c[k]=sky[k];}
    else{
      float fp=T/p.f;float lv=log2f(max(1.f,fp*1.2f/sqrtf(max(.14f,-dz))));int l0=min(4,(int)lv),l1=min(4,l0+1);float fr=min(1.f,lv-l0);float A[4],A2[4];alb(X,Y,l0,A);if(fr>.02f&&l1>l0){alb(X,Y,l1,A2);for(int k=0;k<4;k++)A[k]+=(A2[k]-A[k])*fr;}
      float glint=0;
      if(kind==1){ // water
        float dp=max(0.f,p.L-h);bool old=h<=0;float tt=p.t,q=min(1.f,1.5f/fp),e=1.5f,sc=p.scale;float ax=X*2.2f*sc+tt*9,ay=Y*2.2f*sc+tt*5,bx=X*4.7f*sc-tt*13,by=Y*4.7f*sc+tt*8,gx=X*.42f*sc+tt*3,gy=Y*.42f*sc-tt*2;
        float h0=nz(ax,ay,0),h1=nz(bx,by,1),h2=nz(gx,gy,0);float n1=((nz(ax+e,ay,0)-h0)*3.2f+(nz(bx+e,by,1)-h1)*1.5f)*q+(nz(gx+e,gy,0)-h2)*4.f,n2=((nz(ax,ay+e,0)-h0)*3.2f+(nz(bx,by+e,1)-h1)*1.5f)*q+(nz(gx,gy+e,0)-h2)*4.f;n1*=p.wave;n2*=p.wave;
        float in=1/sqrtf(n1*n1+n2*n2+1),nx=-n1*in,ny=-n2*in,nv=in;float hx=p.sx-dx,hy=p.sy-dy,hz=p.sz-dz,hl=1/sqrtf(hx*hx+hy*hy+hz*hz);float nh=max(0.f,(nx*hx+ny*hy+nv*hz)*hl);glint=(powf(nh,110)*.40f+powf(nh,800)*1.6f)*p.spec;float co=max(0.f,-(nx*dx+ny*dy+nv*dz)),fres=.02f+.60f*powf(1-co,4.f);
        // colour by depth in metres: foam white, cyan, teal, blue, navy
        static const float D[7]={0,3,12,34,75,400,3500};static const float K[7][3]={{.93f,.90f,.70f},{.88f,.80f,.24f},{.80f,.66f,.10f},{.66f,.42f,.055f},{.52f,.27f,.04f},{.36f,.15f,.028f},{.25f,.085f,.018f}};
        int i=0;while(i<5&&dp>D[i+1])i++;float u=min(1.f,max(0.f,(dp-D[i])/(D[i+1]-D[i])));float w[3];for(int k=0;k<3;k++)w[k]=K[i][k]*(1-u)+K[i+1][k]*u;
        float sh=1+(-n1*.55f-n2*.45f)*1.0f;for(int k=0;k<3;k++)w[k]*=sh*.95f;
        if(!old&&dp<70){float tr=.72f*expf(-dp/16);for(int k=0;k<3;k++)w[k]=w[k]*(1-tr)+A[k]*(.62f+.20f*(k<2))*tr;} // drowned land shows through
        if(p.foam>0){float lace=nz(X*3.1f*sc+tt*6,Y*3.1f*sc-tt*5,2)*.6f+nz(X*7.f*sc,Y*7.f*sc+tt*8,2)*.4f;float ed=dm?max(0.f,p.L-h)*.045f:max(0.f,p.L-E)+(old?-h*.9f:0.f);float sw=1.0f+.6f*sinf(tt*2.2f+nz(X*.8f,Y*.8f,2)*12);float fo=expf(-ed/(1.5f*sw))*ss(.22f,.55f,lace+.25f*expf(-ed/.5f))*p.foam;float r=sinf(ed*1.15f-tt*3.6f+lace*5);fo+=ss(.70f,.98f,r)*expf(-ed/7.f)*.38f*ss(.40f,.65f,lace)*p.foam;fo=min(1.f,fo)*(old&&p.L<.5f&&!dm?.5f:1.f);for(int k=0;k<3;k++)w[k]=w[k]*(1-fo)+(.98f-.015f*k)*fo;}
        if(p.see>0&&X>=0&&Y>=0&&X<TW&&Y<TH&&dz<-1e-3f){float hx2=sqrtf(dx*dx+dy*dy)+1e-6f,t=T+.05f,tp=t,tm=T+p.see*3.2f;int it=0;bool hh=false;while(t<tm&&it++<260){float qx=p.cx+dx*t,qy=p.cy+dy*t,qz=p.cz+dz*t;if(qx<1||qy<1||qx>TW-2||qy>TH-2)break;float g2,e2;geo(qx,qy,g2,e2);float gz=(g2>0?fz(g2):LC*g2)+bld(qx,qy);if(qz<=gz){float lo=tp,hi=t;for(int k=0;k<6;k++){float m=(lo+hi)*.5f;geo(p.cx+dx*m,p.cy+dy*m,g2,e2);if(p.cz+dz*m<=(g2>0?fz(g2):LC*g2)+bld(p.cx+dx*m,p.cy+dy*m))hi=m;else lo=m;}t=hi;hh=true;break;}tp=t;t+=max(1.1f,min(9.f,(qz-gz)*.5f))/max(hx2,.35f)*.8f;}
          if(hh){float X2=p.cx+dx*t+n1*1.2f,Y2=p.cy+dy*t+n2*1.2f,z2=p.cz+dz*t,g2,e2;geo(X2,Y2,g2,e2);float b2=bld(p.cx+dx*t,p.cy+dy*t),gz=(g2>0?fz(g2):LC*g2)+b2;int kd=(b2>0&&z2<gz-.9f)?2:(p.rock>0&&z2<gz-1.5f)?3:0;if(kd==0&&b2<=0){float X3=p.cx+dx*t,Y3=p.cy+dy*t;float q=max(max(bld(X3+.9f,Y3),bld(X3-.9f,Y3)),max(bld(X3,Y3+.9f),bld(X3,Y3-.9f)));if(q>0&&z2>gz+.8f)kd=2;}float A3[4],cc[3];alb(X2,Y2,0,A3);float sl=p.L;const_cast<P&>(p).L=0;solid(kd,p.cx+dx*t,p.cy+dy*t,z2,g2,1e3f,t/p.f,A3,cc);const_cast<P&>(p).L=sl;float len=(t-T),tr=expf(-len/p.see)*.92f;static const float ab[3]={.98f,.84f,.50f};float caus=.85f+.5f*powf(max(0.f,1-fabsf(2*nz(X2*1.7f+tt*9,Y2*1.7f-tt*7,0)-1)),6.f);for(int k=0;k<3;k++){float q=tr*powf(ab[k],len/p.see*2.2f);w[k]=w[k]*(1-q)+cc[k]*caus*ab[k]*q;}}}
        for(int k=0;k<3;k++)c[k]=w[k]*(1-fres)+(hor[k]*1.6f)*fres;
        if(p.hl>0&&!old&&(MK.empty()||(X>=0&&Y>=0&&X<TW&&Y<TH&&MK[(size_t)((int)Y)*TW+(int)X]>127))){float al=p.hl*(.62f+.16f*sinf((X+Y)*.09f-p.t*6));static const float hc[3]={.20f,.24f,.98f};for(int k=0;k<3;k++)c[k]=c[k]*(1-al)+hc[k]*al*(.80f+.35f*sh);}
        if(p.ghost>0){float g=A[3]*p.ghost;for(int k=0;k<3;k++){static const float gd[3]={.36f,.86f,1.f};c[k]=c[k]*(1-g*.75f)+gd[k]*g*.90f;}}
        c[0]+=glint*.75f;c[1]+=glint*.92f;c[2]+=glint;
      }else solid(kind,X,Y,z,h,E,fp,A,c);
      if(X>=0&&Y>=0&&X<TW-1&&Y<TH-1){float lu=(c[0]+c[1]+c[2])*.3333f;
        if(p.ova>0&&!OV.empty()){float ix=min(max(X,0.f),TW-1.01f),iy=min(max(Y,0.f),TH-1.01f);int i=ix,j=iy;float a=ix-i,b=iy-j;const u8*q0=&OV[((size_t)j*TW+i)*4],*q1=q0+TW*4;float o4[4];for(int k=0;k<4;k++)o4[k]=((q0[k]*(1-a)+q0[k+4]*a)*(1-b)+(q1[k]*(1-a)+q1[k+4]*a)*b)*(1.f/255);float al=p.ova*o4[3];if(!ZT.empty()){float q=ch1(ZT,X,Y);al*=q>254?0:ss(q-1.f,q+6.f,p.zt*254);}for(int k=0;k<3;k++)c[k]=c[k]*(1-al)+o4[k]*(.30f+1.55f*lu)*al;}
        if(p.za>0&&!ZT.empty()){float q=ch1(ZT,X,Y),zt=p.zt*254;if(q<254.6f){float w=max(1.f,fp*1.2f),in=ss(q-.6f,q+.8f,zt);float al=p.za*in*(.46f+.03f*sinf((X+Y)*.035f-p.t*3));const float zc[3]={p.zr,p.zg,p.zb};for(int k=0;k<3;k++)c[k]=kind==1?c[k]*(1-al*.80f)+zc[k]*(1.05f+.7f*lu)*al:c[k]*(1-al)+zc[k]*(.26f+1.35f*lu)*al;
          float n=max(max(ch1(ZT,X+w*2.6f,Y),ch1(ZT,X-w*2.6f,Y)),max(ch1(ZT,X,Y+w*2.6f),ch1(ZT,X,Y-w*2.6f)));float rim=in*(n>zt+.8f?1.f:0.f);rim=max(rim,p.zt<.995f?in*expf(-(zt-q)*(zt-q)*.10f)*.75f:0.f);rim*=min(1.f,p.za*1.3f);for(int k=0;k<3;k++)c[k]=c[k]*(1-rim)+min(1.1f,zc[k]*1.15f+.22f)*rim;}}}
      if(p.cloud>0){float th=.56f+(1-p.cloud)*.34f;float u=(X+p.sx/p.sz*p.cz0)*.17f+p.t*1.3f,v=(Y+p.sy/p.sz*p.cz0)*.17f+p.t*.5f;float cs=ss(th,th+.18f,nz(u,v,2))*.32f;for(int k=0;k<3;k++)c[k]*=1-cs;}
      float bd=min(min(X,TW-X),min(Y,TH-Y));float fo=1-expf(-powf(T/p.fog,2.6f));if(LA>0&&bd<520){bd+=(nz(X*.6f,Y*.6f,2)-.5f)*260;fo=max(fo,1-ss(10.f,380.f,bd));}for(int k=0;k<3;k++)c[k]=c[k]*(1-fo)+hor[k]*fo;
    }
    if(p.cloud>0&&dz<-1e-3f&&p.cz>p.cz0){float tc=(p.cz0-p.cz)/dz;if(tc<T){float th=.56f+(1-p.cloud)*.34f;float u=(p.cx+dx*tc)*.17f+p.t*1.3f,v=(p.cy+dy*tc)*.17f+p.t*.5f;float dt=(nz(u*3.7f,v*3.7f,2)-.5f)*.17f+(nz(u*11.f,v*11.f,1)-.5f)*.07f,d=nz(u,v,2)+dt,al=ss(th,th+.14f,d);if(al>0){float s=nz(u+p.sx*6,v+p.sy*6,2)+(nz(u*3.7f+p.sx*7,v*3.7f+p.sy*7,2)-.5f)*.17f;float li=min(1.05f,max(.55f,.90f+1.15f*(d-s)));float qx=p.cx+dx*tc,qy=p.cy+dy*tc,bq=min(min(qx,TW-qx),min(qy,TH-qy));al*=ss(60.f,500.f,bq);float near=ss(60.f,420.f,tc),fo=1-expf(-powf(tc/p.fog,2.6f));al*=.92f*near;for(int k=0;k<3;k++){float q=li*(1-fo)+hor[k]*fo;c[k]=c[k]*(1-al)+q*al;}}}}
    float vx=(x+.5f)/W-.5f,vy=(y+.5f)/H-.5f,vg=1.05f-.50f*(vx*vx+vy*vy*.8f);u8*o=out+((size_t)y*W+x)*3;for(int k=0;k<3;k++){float v=c[k]*vg*p.bright;v=v<0?0:v>.82f?.82f+.18f*(1-expf(-(v-.82f)/.18f)):v;o[k]=(u8)(v*255+.5f);}
  }}
