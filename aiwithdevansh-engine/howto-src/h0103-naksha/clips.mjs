const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), rp=(t,a,b)=>cl((t-a)/(b-a)), io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}, mix=(a,b,k)=>a+(b-a)*k, es=x=>{x=cl(x);return x*x*(3-2*x)};
export const clips={
 hook:{n:84,f:t=>({build:1,day:0,sofa:0,az:mix(.66,.26,es(t/2.8)*.6+t/2.8*.4),el:mix(.98,.9,t/2.8),dist:mix(170,160,es(t/2.8)),tx:0,ty:1,tz:-1.2})},
 build:{n:174,f:t=>{const c=io(rp(t,.45,2.7));return{day:0,sofa:0,build:mix(0,1,rp(t,.55,5.25)),az:mix(0,.5,c)-.16*es(rp(t,2.2,5.8)),el:mix(1.5,.95,c),dist:mix(184,164,c),tx:0,ty:mix(0,1,c),tz:mix(.6,-1.2,c)}}},
 night:{n:108,f:t=>({build:1,sofa:0,day:es(rp(t,.55,2.7)),az:mix(.44,-.36,es(t/3.6)*.5+t/3.6*.5),el:mix(.92,.8,es(t/3.6)),dist:mix(158,146,es(t/3.6)),tx:0,ty:1,tz:-1})},
 sofa:{n:102,f:t=>({build:1,day:0,sofa:es(rp(t,1.95,2.3)),az:mix(-.62,-.38,t/3.4),el:mix(1.06,1,t/3.4),dist:mix(94,86,es(t/3.4)),tx:-8.3,ty:1,tz:6.2})},
 top:{n:1,f:()=>({build:1,day:0,sofa:1,az:0,el:1.5,dist:150,tx:0,ty:0,tz:0})}};
