const W=1080,H=1920,PI=Math.PI,TAU=PI*2;
const cv=document.getElementById('c'),X=cv.getContext('2d');
const cl=(v,a=0,b=1)=>Math.min(Math.max(v,a),b),lerp=(a,b,k)=>a+(b-a)*k;
const eo=t=>1-Math.pow(1-cl(t),3),ei=t=>Math.pow(cl(t),3),io=t=>{t=cl(t);return t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2};
const back=t=>{t=cl(t);const c=1.7;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)};
const pr=(t,a,d)=>cl((t-a)/d);
const rnd=i=>{const s=Math.sin(i*127.1+311.7)*43758.5453;return s-Math.floor(s)};
const nz=(t,s=0)=>Math.sin(t*1.3+s*7)*.5+Math.sin(t*2.7+s*3.1)*.3+Math.sin(t*5.1+s)*.2;
function lg(c,x0,y0,x1,y1,st){const g=c.createLinearGradient(x0,y0,x1,y1);st.forEach(([o,k])=>g.addColorStop(o,k));return g}
function rg(c,x,y,r,st,r0=0){const g=c.createRadialGradient(x,y,r0,x,y,r);st.forEach(([o,k])=>g.addColorStop(o,k));return g}
function el(c,x,y,rx,ry,f,r=0){c.beginPath();c.ellipse(x,y,Math.max(rx,0),Math.max(ry,0),r,0,TAU);if(f){c.fillStyle=f;c.fill()}}
function rr(c,x,y,w,h,r,f){c.beginPath();c.roundRect(x,y,w,h,r);if(f){c.fillStyle=f;c.fill()}}
function pg(c,p,f){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();if(f){c.fillStyle=f;c.fill()}}
function ln(c,p,col,w,cap='round'){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.strokeStyle=col;c.lineWidth=w;c.lineCap=cap;c.lineJoin='round';c.stroke()}
function glow(c,x,y,r,rgb,a=1){c.save();c.globalCompositeOperation='lighter';el(c,x,y,r,r,rg(c,x,y,r,[[0,`rgba(${rgb},${.85*a})`],[.25,`rgba(${rgb},${.35*a})`],[1,`rgba(${rgb},0)`]]));c.restore()}
function tx(c,s,x,y,sz,col,al='center',wt=800,ls=0){c.font=`${wt} ${sz}px BC`;c.textAlign=al;c.textBaseline='middle';c.letterSpacing=ls+'px';c.fillStyle=col;c.fillText(s,x,y);c.letterSpacing='0px'}
const LC={};function layer(k,w,h,fn,blur=0){if(!LC[k]){const a=document.createElement('canvas');a.width=w;a.height=h;const c=a.getContext('2d');fn(c);if(blur){const b=document.createElement('canvas');b.width=w;b.height=h;const d=b.getContext('2d');d.filter=`blur(${blur}px)`;d.drawImage(a,0,0);LC[k]=b}else LC[k]=a}return LC[k]}
function cam(c,z=1,x=540,y=960,rot=0,fn){c.save();c.translate(540,960);c.rotate(rot);c.scale(z,z);c.translate(-x,-y);fn();c.restore()}
function rays(c,x,y,ang,sp,len,n,col,a,t){c.save();c.globalCompositeOperation='lighter';for(let i=0;i<n;i++){const k=ang+(i/(n-1)-.5)*sp,w=.03+.03*rnd(i),al=a*(.5+.5*Math.sin(t*.7+i*2));pg(c,[[x,y],[x+Math.cos(k-w)*len,y+Math.sin(k-w)*len],[x+Math.cos(k+w)*len,y+Math.sin(k+w)*len]],rg(c,x,y,len,[[0,`rgba(${col},${al})`],[1,`rgba(${col},0)`]]))}c.restore()}
function dust(c,t,n,col,seed=0,a=.6){for(let i=0;i<n;i++){const x=(rnd(i+seed)*W+Math.sin(t*.4+i)*40+t*8*(rnd(i+9)-.5)+W)%W,y=(rnd(i*3+seed)*H-t*18*(.4+rnd(i+5))+H*20)%H;el(c,x,y,1.5+rnd(i+2)*3.5,1.5+rnd(i+2)*3.5,`rgba(${col},${a*(.3+.7*Math.abs(Math.sin(t+i)))})`)}}
const grain=(()=>{const a=document.createElement('canvas');a.width=a.height=540;const c=a.getContext('2d'),d=c.createImageData(540,540);for(let i=0;i<540*540;i++){const v=rnd(i*.731)*255;d.data[i*4]=d.data[i*4+1]=d.data[i*4+2]=v;d.data[i*4+3]=20}c.putImageData(d,0,0);return a})();
function post(c,t,v=.55){c.fillStyle=rg(c,540,900,1250,[[0,'rgba(0,0,0,0)'],[.55,'rgba(0,0,0,0)'],[1,`rgba(4,2,16,${v})`]]);c.fillRect(0,0,W,H);c.save();c.globalCompositeOperation='overlay';const o=Math.floor(t*12),ox=-Math.floor(rnd(o)*540),oy=-Math.floor(rnd(o+7)*540);for(let x=ox;x<W;x+=540)for(let y=oy;y<H;y+=540)c.drawImage(grain,x,y);c.restore()}
/* ---------- LIA ---------- */
const SK='#c08457',SK2='#9a6240',HR='#2b1a35',HR2='#46305a',HD='#ff8a3c',HD2='#d9601c',LG='#39406e',LG2='#262b4e';
function limb(c,x,y,a1,l1,a2,l2,w,col,col2){const x2=x+Math.sin(a1)*l1,y2=y+Math.cos(a1)*l1,x3=x2+Math.sin(a2)*l2,y3=y2+Math.cos(a2)*l2;ln(c,[[x,y],[x2,y2],[x3,y3]],col2||col,w);ln(c,[[x-w*.1,y],[x2-w*.1,y2],[x3-w*.1,y3]],col,w*.74);return[x3,y3,a2]}
function puff(c,x,y,r,seed){el(c,x,y,r,r,HR);for(let i=0;i<9;i++){const a=i/9*TAU+seed;el(c,x+Math.cos(a)*r*.82,y+Math.sin(a)*r*.82,r*.36,r*.36,HR)}el(c,x-r*.3,y-r*.35,r*.42,r*.3,HR2,-.5)}
function headF(c,o){const f=o.f||{},b=f.eyes??1; // front head centered 0,0
 puff(c,-74,-66,40,1);puff(c,74,-66,40,2);
 el(c,-80,6,14,20,SK2);el(c,80,6,14,20,SK2);
 c.beginPath();c.ellipse(0,0,80,86,0,0,TAU);c.fillStyle=lg(c,-70,-60,70,80,[[0,'#d0956a'],[.55,SK],[1,SK2]]);c.fill();
 el(c,-46,34,17,10,'rgba(235,90,80,.28)');el(c,46,34,17,10,'rgba(235,90,80,.28)');
 c.beginPath();c.moveTo(-84,-4);c.bezierCurveTo(-96,-124,96,-124,84,-4);c.bezierCurveTo(70,-40,44,-52,18,-50);c.bezierCurveTo(6,-30,-40,-34,-56,-38);c.bezierCurveTo(-74,-30,-78,-16,-84,-4);c.fillStyle=HR;c.fill();
 c.beginPath();c.moveTo(-50,-70);c.quadraticCurveTo(-10,-94,34,-80);c.strokeStyle=HR2;c.lineWidth=9;c.lineCap='round';c.stroke();
 const lx=(f.lx||0)*6,ly=(f.ly||0)*6,w=f.wide?1.22:1;
 for(const s of[-1,1]){const ex=s*32;if(b<.12){c.beginPath();c.arc(ex,4,14,.15*PI,.85*PI);c.strokeStyle=HR;c.lineWidth=6;c.stroke()}else{el(c,ex,4,16*w,19*w*b,'#fff');c.save();el(c,ex,4,16*w,19*w*b);c.clip();el(c,ex+lx,5+ly,10,13,'#3a2140');el(c,ex+lx-3,ly,4,5,'#fff');c.restore();c.beginPath();c.ellipse(ex,4,16*w,19*w*b,0,PI*1.05,PI*1.95);c.strokeStyle=HR;c.lineWidth=5;c.stroke()}
  const br=f.brow||0;ln(c,[[ex-s*16,-28+br*8-(f.wide?13:0)],[ex+s*15,-28-br*5-(f.wide?3:0)]],HR,7)}
 el(c,0,26,6,4,SK2);const m=f.m||0,op=f.open||0;if(op>.05)el(c,0,52,13+6*op,18*op,'#5a1f2e');else{c.beginPath();c.moveTo(-17,50-m*4);c.quadraticCurveTo(0,50+m*14,17,50-m*4);c.strokeStyle='#5a2a2a';c.lineWidth=6;c.lineCap='round';c.stroke()}
 if(f.tear){el(c,38,30+f.tear*26,6,9,'rgba(170,225,255,.9)')}}
function headS(c,o){const f=o.f||{},b=f.eyes??1; // side, facing right
 puff(c,-62,-58,46,1);
 c.beginPath();c.ellipse(0,0,78,84,0,0,TAU);c.fillStyle=lg(c,70,-60,-60,80,[[0,'#d0956a'],[.5,SK],[1,SK2]]);c.fill();
 el(c,78,20,12,9,SK);el(c,48,36,16,10,'rgba(235,90,80,.28)');
 c.beginPath();c.moveTo(66,-44);c.bezierCurveTo(30,-108,-86,-96,-82,10);c.bezierCurveTo(-80,60,-46,66,-36,40);c.bezierCurveTo(-34,6,-10,-10,6,-34);c.bezierCurveTo(26,-36,50,-36,66,-44);c.fillStyle=HR;c.fill();
 c.beginPath();c.moveTo(-50,-46);c.quadraticCurveTo(-14,-80,30,-68);c.strokeStyle=HR2;c.lineWidth=9;c.lineCap='round';c.stroke();
 el(c,-24,14,12,17,SK2);
 const w=f.wide?1.2:1;if(b<.12){c.beginPath();c.arc(42,4,13,.15*PI,.85*PI);c.strokeStyle=HR;c.lineWidth=6;c.stroke()}else{el(c,42,4,13*w,18*w*b,'#fff');c.save();el(c,42,4,13*w,18*w*b);c.clip();el(c,47+(f.lx||0)*3,5+(f.ly||0)*5,9,13,'#3a2140');el(c,45,0,3.5,5,'#fff');c.restore();c.beginPath();c.ellipse(42,4,13*w,18*w*b,0,PI*1.05,PI*1.95);c.strokeStyle=HR;c.lineWidth=5;c.stroke()}
 ln(c,[[28,-30-(f.wide?6:0)],[58,-28-(f.wide?8:0)+(f.brow||0)*8]],HR,7);
 const op=f.open||0;if(op>.05)el(c,58,48,9+3*op,15*op,'#5a1f2e');else{c.beginPath();c.moveTo(46,50);c.quadraticCurveTo(58,50+(f.m||0)*9,68,46);c.strokeStyle='#5a2a2a';c.lineWidth=6;c.lineCap='round';c.stroke()}}
function scarf(c,x,y,t,dir,len=230,amp=1){c.save();c.beginPath();const n=14,u=[],d=[];for(let i=0;i<=n;i++){const k=i/n,px=x+dir*k*len,py=y+Math.sin(t*7-k*5)*26*k*amp+k*k*40*(1-amp*.6);u.push([px,py-17+5*k]);d.push([px,py+17+8*k])}c.moveTo(...u[0]);u.forEach(p=>c.lineTo(...p));d.reverse().forEach(p=>c.lineTo(...p));c.closePath();c.fillStyle=lg(c,x,0,x+dir*len,0,[[0,'#ffe27a'],[1,'#ffb52e']]);c.fill();c.restore()}
// feet baseline at 0,0 ; height ~ 520
function lia(c,o){const t=o.t||0,p=o.p||{};c.save();c.translate(o.x,o.y);c.scale((o.flip?-1:1)*o.s,o.s);c.rotate(o.rot||0);
 const br=Math.sin(t*2.4)*3;
 if(o.view=='s'){const hy=-178+(p.dy||0),ln_=p.lean||0;c.translate(0,hy);
  const sx=Math.sin(ln_)*150,sy=-Math.cos(ln_)*150;
  if(o.scarf)scarf(c,sx-20,sy+8,t,-1,250,1);
  let q=limb(c,sx,sy+30,p.a2?.[0]??.2,72,p.a2?.[1]??.3,66,38,HD2,'#b84d12');el(c,q[0],q[1],20,20,SK2);
  q=limb(c,0,0,p.l2?.[0]??0,86,p.l2?.[1]??0,84,44,LG2,'#1b1f3a');c.save();c.translate(q[0],q[1]);c.rotate(-(p.l2?.[1]??0)*.7);rr(c,-20,-10,64,30,14,'#d8d3e6');c.restore();
  q=limb(c,0,0,p.l1?.[0]??0,86,p.l1?.[1]??0,84,48,LG,LG2);c.save();c.translate(q[0],q[1]);c.rotate(-(p.l1?.[1]??0)*.7);rr(c,-20,-12,68,34,15,'#fff');rr(c,-20,12,68,10,5,'#ff8a3c');c.restore();
  ln(c,[[0,-6],[sx,sy+34]],HD2,104);ln(c,[[-6,-8],[sx-6,sy+34]],HD,88);ln(c,[[-34,10],[30,10]],'#c4531a',12);
  c.save();c.translate(sx+8,sy-82+br);c.rotate((p.head||0)+ln_*.3);headS(c,o);c.restore();
  if(o.scarf)rr(c,sx-46,sy-14,96,38,18,'#ffd257');
  q=limb(c,sx,sy+34,p.a1?.[0]??-.2,74,p.a1?.[1]??.1,68,42,HD,HD2);el(c,q[0],q[1],21,21,SK);o.hand=q
 }else{const hy=-178+(p.dy||0);c.translate(0,hy);
  if(o.scarf)scarf(c,20,-150,t,1,210,.8);
  for(const s of[-1,1]){const l=p[s<0?'l1':'l2']||[0,0];const q=limb(c,s*26,0,s*.05+l[0],86,s*.03+l[1],84,48,LG,LG2);rr(c,q[0]-28+s*6,q[1]-10,56,34,15,'#fff');rr(c,q[0]-28+s*6,q[1]+14,56,10,5,'#ff8a3c')}
  c.beginPath();c.moveTo(-48,-160+br*.5);c.bezierCurveTo(-74,-120,-66,-20,-62,14);c.quadraticCurveTo(0,30,62,14);c.bezierCurveTo(66,-20,74,-120,48,-160+br*.5);c.closePath();c.fillStyle=lg(c,-60,0,60,0,[[0,'#ff9c55'],[.6,HD],[1,HD2]]);c.fill();
  rr(c,-34,-60,68,46,14,'rgba(150,55,10,.28)');ln(c,[[-14,-146],[-16,-108]],'#ffe9d2',5);ln(c,[[14,-146],[16,-108]],'#ffe9d2',5);
  c.save();c.translate(p.hx||0,-232+br+(p.hy||0));c.rotate(p.head||0);headF(c,o);c.restore();
  if(o.scarf)rr(c,-52,-166+br*.5,104,36,18,'#ffd257');
  o.hands=[];for(const s of[-1,1]){const a=p[s<0?'a1':'a2']||[.16,.06];const q=limb(c,s*56,-132,s*a[0],76,s*a[1],68,42,HD,HD2);el(c,q[0],q[1],21,21,SK);o.hands.push(q)}
 }c.restore()}
const OF=document.createElement('canvas');OF.width=W;OF.height=H;const OX=OF.getContext('2d');
// draws char with unified lighting
function lit(c,fn,st,x0=0,y0=0,x1=W,y1=0,out){OX.save();OX.setTransform(1,0,0,1,0,0);OX.clearRect(0,0,W,H);OX.setTransform(c.getTransform());fn(OX);OX.globalCompositeOperation='source-atop';OX.setTransform(c.getTransform());OX.fillStyle=lg(OX,x0,y0,x1,y1,st);OX.fillRect(-3000,-3000,9000,9000);OX.restore();c.save();c.setTransform(1,0,0,1,0,0);if(out){c.shadowColor=out;c.shadowBlur=26}c.drawImage(OF,0,0);c.restore()}
const runP=ph=>{const a=Math.sin(ph),b=Math.cos(ph);return{lean:.26,dy:-Math.abs(b)*16+4,l1:[a*.95,a*.95-.55-.55*Math.max(0,b)],l2:[-a*.95,-a*.95-.55-.55*Math.max(0,-b)],a1:[-a*1.0,-a*1.0+1.3],a2:[a*1.0,a*1.0+1.3]}};
