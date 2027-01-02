// 2BHK, 30 x 30 ft. x = right, z = down the page (front of the house). All numbers in feet.
export const ROOMS=[
 {id:'bed2',n:'BEDROOM 2',d:"11' × 11'",x:0,z:0,w:11,h:11},{id:'bath',n:'BATH',d:"5'6\" × 8'",x:11,z:0,w:5.5,h:8},{id:'lobby',n:'',d:'',x:11,z:8,w:5.5,h:3},
 {id:'kit',n:'KITCHEN',d:"8' × 11'",x:16.5,z:0,w:8,h:11},{id:'bath2',n:'BATH',d:"5'6\" × 11'",x:24.5,z:0,w:5.5,h:11},
 {id:'hall',n:'HALL + DINING',d:"18' × 19'",x:0,z:11,w:18,h:19},{id:'mas',n:'MASTER BEDROOM',d:"12' × 14'",x:18,z:11,w:12,h:14},{id:'bal',n:'BALCONY',d:"12' × 5'",x:18,z:25,w:12,h:5}];
// walls: a..b along axis, at fixed line c. o = openings [from,to,type]
export const WALLS=[
 {ax:'x',c:0,a:0,b:30,t:.75,o:[[3,8,'win'],[12.7,14.8,'vent'],[20,23.5,'win'],[26,28.5,'vent']]},
 {ax:'z',c:0,a:0,b:30,t:.75,o:[[19.5,27,'win']]},
 {ax:'x',c:30,a:0,b:18,t:.75,o:[[2,9,'win'],[12.5,16,'main']]},
 {ax:'z',c:30,a:0,b:25,t:.75,o:[]},
 {ax:'z',c:18,a:25,b:30,t:.6,o:[[26,29,'slide']]},
 {ax:'x',c:25,a:18,b:30,t:.6,o:[[20,27.5,'slide']]},
 {ax:'x',c:11,a:0,b:11,t:.45,o:[]},{ax:'x',c:11,a:16.5,b:30,t:.45,o:[[26,28.5,'door']]},
 {ax:'z',c:11,a:0,b:11,t:.45,o:[[8.2,10.6,'door']]},{ax:'z',c:16.5,a:0,b:11,t:.45,o:[[8.2,10.6,'door']]},
 {ax:'x',c:8,a:11,b:16.5,t:.45,o:[[12.3,14.7,'door']]},{ax:'z',c:24.5,a:0,b:11,t:.45,o:[]},
 {ax:'z',c:18,a:11,b:25,t:.45,o:[[12,15,'door']]}];
export const SHEET={x:-6.5,z:-6,w:43,h:45};
/** Draw the naksha. Same drawing is the picture given to Claude and the paper under the 3D home. */
export function drawPlan(px,prog=1){ const S=SHEET,k=px/S.w,c=document.createElement('canvas'); c.width=px; c.height=Math.round(S.h*k); const g=c.getContext('2d');
 const X=x=>(x-S.x)*k,Z=z=>(z-S.z)*k; g.fillStyle='#FBF8F0'; g.fillRect(0,0,c.width,c.height);
 g.strokeStyle='#DCE6EE'; g.lineWidth=k*.03; for(let i=Math.ceil(S.x);i<S.x+S.w;i++){g.beginPath();g.moveTo(X(i),0);g.lineTo(X(i),c.height);g.stroke()} for(let i=Math.ceil(S.z);i<S.z+S.h;i++){g.beginPath();g.moveTo(0,Z(i));g.lineTo(c.width,Z(i));g.stroke()}
 const ink='#1E2A44',red='#D8432F'; g.strokeStyle=ink; g.lineWidth=k*.1; g.strokeRect(X(S.x+.9),Z(S.z+.9),(S.w-1.8)*k,(S.h-1.8)*k);
 const txt=(s,x,z,sz,col=ink,w=700,al='center',rot=0)=>{g.save();g.translate(X(x),Z(z));g.rotate(rot);g.fillStyle=col;g.font=`${w} ${sz*k}px Archivo, Arial`;g.textAlign=al;g.textBaseline='middle';g.fillText(s,0,0);g.restore()};
 // walls
 for(const w of WALLS){ const seg=(a,b)=>{g.fillStyle=ink; if(w.ax==='x')g.fillRect(X(a-.0)-(a===w.a?w.t/2*k:0),Z(w.c-w.t/2),(b-a)*k+(a===w.a?w.t/2*k:0)+(b===w.b?w.t/2*k:0),w.t*k); else g.fillRect(X(w.c-w.t/2),Z(a)-(a===w.a?w.t/2*k:0),w.t*k,(b-a)*k+(a===w.a?w.t/2*k:0)+(b===w.b?w.t/2*k:0))};
  let p=w.a; for(const [a,b] of w.o){seg(p,a);p=b} seg(p,w.b);
  g.lineWidth=k*.07; g.strokeStyle=ink; for(const [a,b,ty] of w.o){ const L=b-a; if(ty==='win'||ty==='vent'||ty==='slide'){ for(const o of [-.5,0,.5]){g.beginPath(); if(w.ax==='x'){g.moveTo(X(a),Z(w.c+o*w.t*.8));g.lineTo(X(b),Z(w.c+o*w.t*.8))}else{g.moveTo(X(w.c+o*w.t*.8),Z(a));g.lineTo(X(w.c+o*w.t*.8),Z(b))} g.stroke()} }
   else { g.strokeStyle=red; g.beginPath(); if(w.ax==='x'){const s=ty==='main'?-1:(w.c===8?-1:-1); g.moveTo(X(a),Z(w.c));g.lineTo(X(a),Z(w.c+s*L));g.arc(X(a),Z(w.c),L*k,s<0?-Math.PI/2:Math.PI/2,0,s>0)} else {const s=w.c===16.5?1:w.c===18?1:-1; g.moveTo(X(w.c),Z(a));g.lineTo(X(w.c+s*L),Z(a));g.arc(X(w.c),Z(a),L*k,s>0?0:Math.PI,Math.PI/2,s<0)} g.stroke(); g.strokeStyle=ink } } }
 g.lineWidth=k*.12; g.strokeRect(X(18),Z(25),12*k,5*k);
 // names
 for(const r of ROOMS) if(r.n){ const small=r.w<7; const cx=r.x+r.w/2, cz=r.z+r.h/2+(r.id==='hall'?1:0); const s=small?.72:r.id==='hall'?1.15:.95; txt(r.n,cx,cz-.55*s/.8,s,ink,800); txt(r.d,cx,cz+.65*s/.8,s*.82,red,650) }
 // dimensions
 g.strokeStyle=red; g.lineWidth=k*.06; const dim=(x1,z1,x2,z2,s)=>{g.beginPath();g.moveTo(X(x1),Z(z1));g.lineTo(X(x2),Z(z2));g.stroke(); for(const [x,z] of [[x1,z1],[x2,z2]]){g.beginPath();g.moveTo(X(x)-k*.35,Z(z)+k*.35);g.lineTo(X(x)+k*.35,Z(z)-k*.35);g.stroke()} const v=x1===x2; g.fillStyle='#FBF8F0'; const mx=(x1+x2)/2,mz=(z1+z2)/2; g.fillRect(X(mx)-k*(v?.7:1.6),Z(mz)-k*(v?1.6:.7),k*(v?1.4:3.2),k*(v?3.2:1.4)); txt(s,mx,mz,1.05,red,800,'center',v?-Math.PI/2:0)};
 dim(0,-2.6,30,-2.6,"30'"); dim(-3,0,-3,30,"30'"); dim(32.6,0,32.6,11,"11'"); dim(32.6,11,32.6,25,"14'"); dim(32.6,25,32.6,30,"5'");
 // title block
 g.fillStyle=ink; g.fillRect(X(-3),Z(33.2),33*k,3.6*k); txt("2BHK NAKSHA",-1.8,35.05,1.75,'#FBF8F0',900,'left'); txt("900 SQ FT",28.8,35.05,1.45,'#FFDD00',800,'right');
 return c }
