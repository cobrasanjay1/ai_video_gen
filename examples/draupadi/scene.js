const canvas=document.querySelector('canvas'),c=canvas.getContext('2d',{alpha:false}),{cos,sin,PI,atan2,hypot,acos,pow}=Math
let t,ink='#210f1a',black='#171321',wine='#700d29',red='#c21b32',sun='#ffdd86',gold='#d88a33',bronze='#74321f'
function push(x=0,y=0,r=0,s=1,h=s){c.save();c.translate(x,y);c.rotate(r);c.scale(s,h)}
function pop(){c.restore()}
function p(a,f,l=ink,w=1.8){let b=new Path2D(a);if(f){c.fillStyle=f;c.fill(b)}if(l){c.strokeStyle=l;c.lineWidth=w;c.stroke(b)}return b}
function line(a,l=ink,w=1.6){p(a,null,l,w)}
function e(x,y,r,h,f,l=null,w=1){c.beginPath();c.ellipse(x,y,r,h,0,0,PI*2);if(f){c.fillStyle=f;c.fill()}if(l){c.strokeStyle=l;c.lineWidth=w;c.stroke()}}
function box(x,y,w,h,f){c.fillStyle=f;c.fillRect(x,y,w,h)}
function grad(x,y,a,b,...cols){let g=c.createLinearGradient(x,y,a,b);cols.forEach((q,i)=>g.addColorStop(i/(cols.length-1),q));return g}
function glow(x,y,r,col){let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.slice(0,7)+'00');box(x-r,y-r,r*2,r*2,g)}
function clamp(v){return Math.max(0,Math.min(1,v))}
function s(a,b,x=t){let k=clamp((x-a)/(b-a));return k*k*(3-2*k)}
function k(...v){let h=v[1];for(let i=2;i<v.length;i+=2)h+=(v[i+1]-v[i-1])*s(v[i-2],v[i]);return h}
function metal(w){return grad(-w,0,w,0,bronze,gold,'#fff1ab',gold,'#a44b20',sun,bronze)}
function jewel(x,y,r){e(x,y,r,r,metal(r),ink,1);e(x,y,r*.61,r*.69,'#8e1027',sun,.9);e(x-r*.21,y-r*.28,r*.18,r*.2,'#fff2b0')}
function band(x,y,w,h){push(x,y);box(-w,-h/2,w*2,h,metal(w));for(let a of [-1,1])line('M'+(-w)+' '+a*h*.5+'h'+2*w,bronze,1.5);line('M'+(-w)+' '+(-h*.26)+'h'+2*w,sun,1.2);pop()}
function lotus(x,y,r,N,alpha){push(x,y);c.globalAlpha*=alpha
 for(let j=0;j<N;j++){c.rotate(PI*2/N);p('M0 0'.replace('M0 0','M0 0'),null,null)
 push(0,0,0,r);line('M0 -.28 Q-.21 -.63 0 -1 Q.21 -.63 0 -.28 M0 -.42 L0 -.87',sun,1.5/r);pop()}
 for(let z of [.23,.3,.78,1,1.04])e(0,0,r*z,r*z,null,sun,1.4);pop()}
function hall(){
 box(-600,-600,2500,1900,grad(0,-120,0,770,'#160f21','#56303a','#e58b39','#321825','#170f20'))
 glow(641,270,510,'#ffb342cc')
 for(let j=-4;j<=4;j++){
 push(640+j*160,0)
 p('M-57 470V185 Q-57 116 0 92Q57 116 57 185V470Z',grad(0,135,0,425,'#8c3724','#ffc45c','#ffebaf'),bronze,9)
 for(let i=-3;i<=3;i++)line('M'+i*15+' 125v360','#81372388',3)
 for(let d=0;d<6;d++)line('M-56 '+(168+d*34)+'h112','#994a3099',2)
 pop()}
 box(-400,467,2200,600,grad(0,467,0,850,'#ad5e36','#53303c','#180f20'))
 for(let j=-13;j<14;j++)line('M640 436L'+(640+j*240)+' 870','#efad643d',1.8)
 for(let y of [494,512,545,593,670,795])box(-500,y,2300,2,'#f9b36448')
 p('M555 467H725L1080 920H200Z','#68152b',gold,6)
 for(let i=0;i<7;i++){let w=115+i*24;box(640-w,406+i*12,w*2,12,'#401e23');box(640-w,406+i*12,w*2,2,gold)}
 e(640,326,95,105,'#57202b',gold,8);lotus(640,327,83,20,.85)
 for(let d of [-1,1]){
 push(640,440,0,d,1)
 for(let j=0;j<6;j++){
  let m=1.35**j
  push(151*m,0,0,m)
  box(-23,-600,46,642,grad(-23,0,23,0,'#faaf4e','#94452b','#462230','#231424'))
  for(let i=-3;i<4;i++){line('M'+i*6+' -430v445','#36182477',2);line('M'+(i*6+1)+' -430v445','#ffca6944',1)}
  for(let y of [-275,-253,-65,-43,9,20,37])band(0,y,y>0?32:25,10)
  for(let i=-2;i<=2;i++){push(i*9,-54,0,.46);jewel(0,0,7);pop()}
  pop()}
 for(let j=0;j<12;j++){
  let m=1.137**j;push(165*m,16*m,0,m)
  e(0,-21,17,28,'#251421');e(0,-49,10,12,'#ac6541');line('M-9 -43Q-1 -34 8 -42L6 -36L0 -32L-7 -37Z',ink,3);line('M-10 -46L-2 -45M3 -45L7 -46',ink,1.3);p('M-11 -51L-8 -64L-3 -58L0 -70L9 -61L11 -51Z',metal(11));line('M-13 -36L9 -15',gold,3)
  box(-22,-4,44,14,'#351725');box(-22,-4,44,2,gold);pop()
 }
 pop()}
 box(-600,-500,2500,1500,grad(0,-20,0,660,'#13091abc','#1d0e2133','#37122044'))
}
let bg
function palace(){
 if(!bg){hall();bg=document.createElement('canvas');bg.width=1280;bg.height=720;bg.getContext('2d').drawImage(canvas,0,0)}
 c.drawImage(bg,0,0)
 for(let x of [159,1121,380,900]){
  let y=x==159||x==1121?363:413;push(x,y,0,y==363?1:.58)
  band(0,46,8,92);band(0,93,29,8)
  p('M-39 -3Q0 61 39 -3Z',metal(40));band(0,-3,41,6)
  glow(0,-20,128+9*sin(12*t),'#ff942de0')
  for(let a=-2;a<=2;a++){push(a*9,-8,.24*sin(8*t+a),.7,.71+.29*sin(12*t+a*3));p('M0 4Q-23 -3 1 -67Q1 -35 12 -22Q22 2 0 4',grad(0,0,0,-65,'#fffec0','#ffba23','#ff652400'),null);pop()}
  pop()}
 for(let j=0;j<6;j++){push(975+j*42,0,.57+.016*sin(t));box(-20,-400,26+j*6,1500,grad(0,-150,0,840,'#ffdc8728','#ffcb6100'));pop()}
}
let skin,shade,hi,B,F,M,K,O,lock,wind,emotion,eye,gaze,tilt,mouth
function colors(kind){
 F=kind=='queen';K=kind=='god';O=kind=='elder';M=!F&&!K
 ;[skin,shade,hi]=K?['#709cd5','#3b498d','#baf3ff']:F?['#e2925b','#a34439','#ffd894']:['#be6940','#753032','#f8ac63']
 lock=O?'#dbccc1':'#171421'; B=O?'#89727b':'#352638'
}
function hair(back){
 for(let d of [-1,1])for(let i=0;i<(F?8:4);i++){
 let length=(F?234:133)-i*8+17*sin(i*4.12+t),ww=wind*(.59+i*.105),dx=-ww*(73+i*6)+sin(t*3+i*.54)*19+d*(35-i*4)
 push(d*(29+i*3),-24+i*3)
 let a='M-18 0 Q-10 52 '+(dx*.32-17)+' 84 T'+dx+' '+length+' Q'+(dx+38)+' '+(length-35)+' '+(dx*.45+22)+' 87 Q23 43 15 0Z'
 p(a,lock,ink,1.25);line('M13 9Q14 57 '+(dx*.44+15)+' 85T'+dx+' '+(length-3),i==7?'#ad6542':B,1.9);pop()
 }}
function face(){
 let r=M?1.12:1;push(0,0,0,r,1)
 e(0,-15,58,62,lock,ink,3)
 for(let d of [-1,1]){push(d*46,10,0,d,1);p('M-4 -8Q14 -22 10 0Q7 17 -3 14Z',skin);line('M2 -3Q11 -12 4 6',shade,2);pop()}
 let mask=p('M-48 -33Q-33 -65 0 -55Q45 -64 48 -27 L44 18L'+(M?'36 45L16 61L0 65L-23 58L-39 40':'36 33Q25 50 4 64Q0 67 -6 63Q-34 43 -41 28')+'L-48 -10Z',skin,ink,2.3)
 push();c.clip(mask)
 p('M-55 -55L40 -54L48 -8L24 -26L10 -20L0 -31L-27 -19L-32 9L-25 10L-31 16L-20 42L4 66L-55 48Z',shade,null)
 p('M14 -43L44 -30L46 10L38 25L41 -5Z',hi,null)
 push(gaze*5,tilt)
 for(let d of [-1,1]){
  push(d*21,-2,0,d,1)
  p('M-15 2Q-4 -19 21 -10L16 1Q-4 -9 -15 2',shade,null)
  let a=eye*12
  let lid='M-15 5 Q-3 '+(6-a*1.75)+' 16 -1 Q5 '+(5+a*.82)+' -15 5Z'
  if(eye>.04){
   let z=p(lid,'#fff0da',ink,1);push();c.clip(z)
   let x=-1+d*gaze*5,y=2+tilt*.34
   e(x,y,7.2,8.4,K?'#15466c':'#482029',ink,1.5);e(x,y-1,4.7,6,'#140d1a');e(x+2*d,y-3,1.9,1.8,'#fff9df');e(x-d*3,y+4,1.4,.8,gold)
   pop()}
  p('M-16 6Q-6 '+(5-a*1.97)+' 14 -4L21 -7L15 0Q-2 '+(6-a*1.54)+' -16 6',ink,ink,1)
  line('M-7 11Q2 13 11 8',shade,1.15)
  push(0,-14,emotion*-.32)
  p('M-17 1Q0 -7 14 -3L20 2Q9 -3 -12 5Z',lock,ink,M?2:1)
  pop();pop()
 }
 if(F){e(0,-19,4.1,4.7,'#a10c25',bronze);e(1,-21,1,1,sun)}
 else line('M-4 -31L0 -15L4 -31',K?'#fffdce':'#982227',3.3)
 p('M-2 2L-6 23L4 24L0 21Z',shade,null);line('M-6 22L-2 25M3 24L6 22',ink,1.25)
 line('M1 11L2 19',hi,1.2)
 if(F)e(6,22,1.9,2,sun,bronze)
 push(0,37)
 p('M-13 0Q-6 -4 0 -2Q5 -4 13 0Q1 '+(8+mouth*11)+' -13 0',F?'#a42c3b':shade,null)
 p('M-12 0Q0 '+(-5*mouth)+' 12 0Q0 '+mouth*14+' -12 0',ink,ink,1)
 if(mouth>.28)line('M-7 .2Q0 -1 7 .2','#ffe8cd',1.5)
 line('M-4 '+(4+mouth*5)+'h7',hi,1.4)
 pop();pop();pop()
 if(O)p('M-47 6Q-26 44 -8 46L11 46Q30 42 43 10Q58 98 0 142Q1 128 -12 122Q-46 110 -47 6Z',lock,B,2)
 if(M)for(let d of [-1,1]){push(0,0,0,d,1);p('M0 28C12 24 27 48 39 24Q35 47 14 38L0 33Z',lock,ink,1);pop()}
 for(let d of [-1,1]){
  push(0,0,0,d,1)
  p('M0 -47Q-1 -76 25 -71Q63 -68 58 -3L46 -12Q32 -32 0 -47',lock,ink,2)
  line('M7 -59Q45 -57 51 -25M15 -65Q53 -56 54 -31',B,2.1)
  push(48,23,.17*sin(5*t+d)+wind*.21);jewel(0,0,5);e(0,12,7,12,null,gold,3);jewel(0,23,6);e(0,31,3,4,sun,bronze);pop();pop()
 }
 if(F){
  line('M0 -74L0 -41',gold,3);jewel(0,-39,7)
  for(let d of [-1,1]){push(0,0,0,d,1);line('M5 -61Q21 -28 49 -30',gold,2);for(let i=0;i<6;i++)e(12+i*6,-47+17*sin(i*.3),2,2,sun,bronze);pop()}
 }else{
  if(!O)p('M-53 -41L-55 -79L-33 -65L-23 -91L-12 -80L0 -112L16 -80L29 -93L34 -66L53 -79L50 -38Z',metal(55))
  band(0,-48,54,17);for(let j=-3;j<=3;j++)jewel(15*j,-48,j?4:11)
  if(K){push(21,-83,.57+.08*sin(t*3));line('M0 0V-63',sun,2);for(let [y,w,h,col] of [[-52,18,39,'#11696a'],[-60,14,21,'#66d8ad'],[-60,11,17,gold],[-59,9,12,'#113e84'],[-57,6,7,ink]])e(0,y,w,h,col);pop()}
 }
 pop()
}
function hand(x,y,ang,d,grip,prayer=false){
 push(x,y,ang, d*(M?1.27:1),M?1.23:1)
 if(grip){
 p('M-11 3L-18 -21L-13 -37Q0 -46 16 -36L20 -15L10 3Z',shade)
 for(let j=0;j<4;j++){push(-14+8*j,-25+.8*j,-.09);p('M-5 -8Q-1 -14 4 -9L5 4Q3 10 -4 7Z',skin,ink,1.25);line('M-3 -5H2',hi,1.4);pop()}
 p('M12 0Q2 -7 1 -15L-8 -25Q-10 -32 -3 -30L10 -23Q23 -17 12 0',skin);pop();return}
 let w=prayer?.54:1
 push(0,0,0,w,1)
 p('M-10 4L-16 -30L13 -32L16 -12L10 4',skin,ink,1.6)
 for(let j=0;j<4;j++){
  let n=[24,31,34,30][j]
  push(-12+j*7.3,-26,prayer?0:(j-1.5)*(.16+.04*sin(t*4)))
  p('M-4 1L-3.6 -'+n+'Q0 -'+(n+7)+' 3.3 -'+n+'L4 1',skin,ink,1.25)
  line('M-2 -12H1',shade,1);pop()}
 p('M5 -4Q9 -22 25 -32Q32 -33 28 -26L18 -4L10 2',skin,ink,1.2)
 line('M-7 -21Q-1 -19 5 -20M10 -18L2 -9',shade,1.2);pop();pop()
}
function limb(x,y,a,b,r,lower){
 let h=hypot(a-x,b-y);push(x,y,atan2(x-a,b-y),r,h)
 let q=p(lower?'M-0.75 0Q-1.34 .26 -.53 1L.53 1Q1.2 .24 .75 0Z':'M-1 .22Q-1.2 -.22 0 -.2Q1.32 -.17 1 .4L.74 .98Q0 1.23 -.74 .98Z',skin,null)
 push();c.clip(q);p('M-1 -.3L-.3 -.3L-.56 .42L.04 1.05H-2Z',shade,null);p('M.74 .1L1 .15L.57 .8Z',hi,null);pop()
 pop()
}
function arm(d,A,front){
 let [x,y,ang,g,pr]=A,r=M?32:22,ax=d*(M?86:69),ay=107
 let dx=x-ax,dy=y-ay,L=hypot(dx,dy)||.1,h=Math.sqrt(Math.max(0,(M?143:114)**2-L*L/4))
 let ex,ey
 if(M||K){
  let side=1
  if(d>0&&dx>0&&O)side=-1
  ex=ax+dx*.5+side*dy/L*h;ey=ay+dy*.5-side*dx/L*h
  if(!O&&!K&&d<0){let u=s(10.76,11.4);ex=ex*u+(ax-61)*(1-u);ey=ey*u+208*(1-u)}
  if(K&&d<0){let u=s(20.6,23.43);ex=-137-58*u;ey=209-33*u}
  if(O){ex=ax+d*74;ey=207}
 }else{
  let v=s(26,27.99)*(1-s(35,37.6))
  let ask=d===1?k(4.2,0,5.9,1,7.9,.88,9,0):0
  let f=s(10.7,12)
  ex=ax+dx*.5+d*(h*(.65+.21*f)+v*23)
  ey=ay+dy*.5+h*(.77*f+.34*(1-f))*(1-v)+v*18
  ex=ex*(1-ask)+(ax+dx*.53)*ask
  ey=ey*(1-ask)+(ay+dy*.52+32)*ask
 }
 if(!front){
  for(let [a,b,u,v,w] of [[ax,ay,ex,ey,r*1.67],[ex,ey,x,y,r*1.24]]){
   c.beginPath();c.moveTo(a,b);c.lineTo(u,v);c.lineWidth=w;c.strokeStyle=ink;c.stroke()}
  limb(ax,ay,ex,ey,r,false);e(ex,ey,r*.78,r*.78,shade);limb(ex,ey,x,y,r*.96,true)
  push(ax,ay,atan2(ax-ex,ey-ay))
  if(F)p('M-24 43L-27 3Q-22 -33 7 -23Q28 -21 24 43Z',grad(-20,0,20,0,wine,red,'#721630'))
  band(0,40,r+3,M?23:13);jewel(0,40,7);pop()
  push(x,y,atan2(x-ex,ey-y))
  for(let i=0;i<(F?5:3);i++)band(0,5+i*6,r*.71+i*.72,5)
  pop()
 }else hand(x,y,ang,d,g,pr)
}
function torso(){
 let w=M?89:69
 push(0,0,0,w/69,1)
 let cloth=F?red:K?'#ffc037':O?'#efe0b2':'#71204a'
 p('M-18 40L-22 78L-65 89Q-86 113 -60 167L-44 237L-58 304H58L44 237L72 122Q85 94 23 78L18 41Z',M||K?skin:wine)
 p('M-20 40L-25 80L-61 95Q-20 97 -3 146Q3 107 20 86L17 48Z',shade,null)
 if(F){
 p('M-23 66Q0 94 23 66L23 90L-23 93Z',skin)
 p('M-63 88L-32 77Q2 134 32 77L64 89L58 180L-56 213Z',grad(-50,0,60,0,wine,red,'#941228'))
 }else{
 line('M-58 129Q-10 155 0 135Q22 154 54 133M-27 171L-3 178L20 172M-25 193L-3 199L23 193',shade,3)
 }
 p('M35 79L69 90Q40 179 -56 233L-65 182Q0 131 35 79Z',grad(-60,150,46,206,cloth,F?wine:bronze,cloth))
 for(let off of [0,8,26])line('M'+(38+off)+' 87Q'+(4+off)+' 144 -59 '+(189+off),off==8?bronze:sun,off==0?5:2)
 for(let j=0;j<3;j++)line('M-36 80Q0 '+(153+j*24)+' 38 80',j==1?gold:sun,3)
 for(let j=-6;j<=6;j++)jewel(j*5,131-.031*(j*5)**2,3.6)
 jewel(0,137,10)
 if(F){
 let step=t<5?sin(t*5)*23:wind*-28
 p('M-44 233Q-77 272 -71 382L'+(-91+step)+' 576Q0 613 '+(103+step)+' 577L75 350Q75 264 44 233Z',grad(-89,0,96,0,wine,red,'#6d112c',red,wine))
 for(let i=-3;i<=3;i++)p('M'+(8*i)+' 249Q'+(25*i)+' 374 '+(step+24*i)+' 575l12 1Z','#480e2380',null)
 line('M'+(-89+step)+' 561q95 26 189 0',gold,13)
 }
 band(0,237,51,21);for(let j=-3;j<=3;j++)jewel(14*j,237,j?4:12);pop()
}
function legs(bend,walk){
 for(let d of [-1,1]){
 let down=M?bend:0,phase=t*5+(d<0?PI:0),shoe=d*(M?117:30)+walk*cos(phase)*56,base=600-down*174-Math.max(0,sin(phase))*25*walk
 let nx=d*(M?91:30)+sin(phase)*20*walk-down*42,ny=410-down*16
 for(let [x,y,a,b,r] of [[shoe,base-14,nx,ny,42],[nx,ny,d*34,263,51]]){
 push(x,y,atan2(a-x,y-b),1,hypot(a-x,b-y)/152)
 p('M-18 6L-41 -132Q-39 -188 39 -160L20 4Z',grad(-38,0,35,0,'#36132e','#a02b48','#441531'),ink,2)
 p('M-9 0L9 -144L-24 -118Z','#44132c',null);band(0,0,23,11);pop()}
 push(shoe,base,0,d,1);p('M-18 -16L16 -16Q23 -6 44 -4Q52 9 -18 5Z',skin);pop()
 }}
function body(kind,X,Y,sz,lean,turn,A,D,opts={}){
 colors(kind)
 let bend=opts.bend||0,walk=opts.walk||0
 push(X,Y,0,sz)
 if(opts.full)legs(bend,walk)
 push(0,257,lean);c.translate(0,-257)
 push(0,4,turn);hair();pop()
 if(opts.back)arm(-1,A,false)
 torso()
 if(!opts.back)arm(-1,A,false)
 arm(1,D,false)
 push(2*sin(t*2),3*cos(t*3),turn);face();pop()
 if(F&&t>26.72&&t<28.78){
  push();c.globalAlpha*=s(26.72,27,t)*(1-s(28.41,28.78,t))
  for(let [d,P] of [[-1,A],[1,D]]){
   let [x,y]=P,dx=x-69*d,dy=y-107,h=Math.sqrt(Math.max(0,114**2-(dx*dx+dy*dy)/4)),v=s(26,27.99)
   let ex=69*d+dx*.5+d*(h*.86+v*23),ey=107+dy*.5+h*.77*(1-v)+v*18
   limb(ex,ey,x,y,21,true)
   push(x,y,atan2(x-ex,ey-y));for(let i=0;i<5;i++)band(0,5+i*6,15+i*.72,5);pop()
  }pop()
 }
 if(opts.cloth)opts.cloth(A,D)
 arm(-1,A,true);arm(1,D,true)
 pop();pop()
}
function strip(x,y,a,b,width,mag,speed,phase=0){
 let path=new Path2D(),top=[],base=[],dt=t*speed+phase
 for(let j=0;j<=80;j++){
 let u=j/80,v=sin(u*PI),X=x+(a-x)*u,Y=y+(b-y)*u+mag*v*sin(PI*3*u-dt),h=width*(.22+v*(.7+.25*cos(u*9-dt)))
 top.push([X,Y-h]);base.unshift([X,Y+h])
 }
 let all=top.concat(base)
 all.forEach(([X,Y],i)=>i?path.lineTo(X,Y):path.moveTo(X,Y))
 path.closePath();c.fillStyle=grad(x,y,a,b,wine,red,'#780d29','#e72a35',wine);c.fill(path)
 push();c.clip(path)
 for(let u of [.06,.13,.37,.69,.83,.94]){
 let l=top.map(([X,Y],j)=>[X,Y+(base[80-j][1]-Y)*u])
 line('M'+l.join('L'),u==.06||u==.94?gold:u==.13?sun:'#570b2c77',u==.06||u==.94?6:2)
 }
 pop()
}
function tug(A,D){
 strip(-1410,124,A[0],A[1]-23,95,87,11)
 strip(A[0],A[1]-23,D[0],D[1]-24,19,5,14)
 strip(D[0],D[1]-24,290,720,82,71,9)
}
function config(){eye=1;gaze=0;tilt=0;mouth=0;wind=.2;emotion=.5}
function blink(...times){for(let a of times)eye*=s(0,.122,Math.abs(t-a))}
function queen(x,y,z){
 let walk=1-s(4,5),appeal=k(4.2,0,5.9,1,7.9,.88,9,0),fear=s(10.7,12),pr=s(16.2,18.4),lift=s(26,28.4),open=s(27.4,30),end=s(34.9,37.35)
 wind=.25+sin(t*2)*.21+s(24,28)*1.1-end*.62
 let shift=walk*sin(t*5)
 gaze=k(2,-.8,3.3,.65,4.8,.9,6.7,-.3,7,.78,11,1,14.5,.66,15.7,-.12,18,0,36,-.5,38,0)
 tilt=k(2,5,5,0,7,-3,11,0,14,3,16,-7,20,-6,35,4,38,0)
 eye=1-.98*pr+.98*s(36.36,37.12)
 emotion=k(3,.35,5,.9,8,1,12,-.65,15,-1,18,-.25,35,0,38,.68)
 mouth=appeal*(.3+.5*Math.abs(sin(8*t)))+.24*fear*(1-pr)
 blink(3,4.7,6.51,8,12.1,14.4,38.45)
 let lean=shift*.045+appeal*.09-.085*fear*(1-pr)+.03*sin(t*2)
 if(t>36)gaze=.36*(1-s(36.7,37.39));let turn=k(2,-.16,4,.09,5,-.06,6.35,.13,8,-.12,12,.08,14,-.17,16,.04,19,-.17,29,.07,36,.18,38,-.06)+.023*sin(t*3)
 let arms=[-1,1].map(d=>{
 let ask=d>0?appeal:appeal*.34
 let a=d*(91+ask*135)+shift*25,b=310-ask*(d>0?218:118)-shift*d*16
 a+=(d*24-a)*fear;b+=(136+d*15-b)*fear
 a+=(d*(6+open*200-end*88)-a)*pr;b+=(126-lift*187+open*52+end*273-b)*pr
 return [a,b,d*(2.98-ask*1.49)*(1-fear)+-d*.12*fear*(1-pr)+d*open*(.96+end*1.8),false,pr>.55&&open<.12]})
 let yy=y+z*(walk*6*Math.cos(t*10)+3*sin(3*t))
 if(t<5.2)e(x,y+603*z,105,13,'#130e1b88')
 body('queen',x,yy,z,lean,turn,...arms,{full:true,walk})
 if(t>14&&t<16.5){
 push(x,yy,0,z);c.translate(0,257);c.rotate(lean);c.translate(0,-257);push(2*sin(t*2),3*cos(t*3),turn)
 let h=s(14.43,16.3)*37
 line('M-26 10l-2 '+h,'#fff5d8a8',1.25);e(-28,10+h,1.7,3.1,'#fffaf8ce');pop();pop()}
}
function prince(x,y,z){
 let v=t<18?t-10.75:t-24.3,fall=s(32.1,33.36),bow=s(33.19,35.8),reach=t<18?s(0,.71,v):1,pull=s(.63,1.32,v)
 let phase=t<18?pull+.12*sin(7*v): .48-.48*cos(5.4*v)
 let r=phase*(1-fall)
 let lean=(-.27+.51*r)*reach*(1-fall)-.35*fall-.39*bow
 gaze=-.9+fall*.9;emotion=1-1.8*s(30,32.8);eye=1-.95*fall;tilt=5*fall
 mouth=.13+r*.67+fall*.2;wind=-.26-r*.56;blink(11.43,13.3,25.5,31)
 let A=[-91-reach*198+110*r+46*fall,284-reach*147+25*r+184*fall,0,reach>.62]
 let D=[94-reach*201+125*r+129*fall,272-reach*102+25*r+149*fall,0,reach>.8]
 let drop=174*fall+34*bow
 e(x,y+606*z,167*z,18*z,'#170e19bd')
 body('prince',x,y+z*drop,z,lean,.1-.33*r+.28*fall,A,D,{full:true,bend:fall,cloth:()=>{let u=s(10.77,11.25);let origin=t<12.2||t>=32.6
 let vx=t<12.2?-748:-800,vy=t<12.2?-54:-85-drop
 strip(origin?vx*cos(lean)+vy*sin(lean):-1350,origin?257-vx*sin(lean)+vy*cos(lean):168+fall*690,A[0],A[1]-23,origin?57:81,origin?29:58,10);strip(A[0],A[1]-23,D[0],D[1]-24,21,7,12);strip(D[0],D[1]-24,290,720,82,71,9)}})
}
function god(){
 let a=s(20.6,23.43)
 box(0,0,1280,720,grad(0,0,1150,650,'#070e21','#154366','#04152b'))
 for(let j=0;j<180;j++)e((j*327.1)%1280,(j*142.77-12*t+720)%720,1.1,1.1,'#c3ecff')
 glow(792,280,509,'#ffc459ac');push(796,236,t*.16);lotus(0,0,318,33,.74);pop()
 eye=.1+.68*s(20.73,21.7)-.49*s(22.8,24.4);tilt=2;gaze=-.51;wind=.56
 body('god',802,302,1.81,.014,.18-.25*a,[-167,205-164*a,-1.63+1.65*a],[93,287,2.97])
 glow(506,637-295*a,52+a*230,'#fff1a6cb')
}
function dice(){
 box(0,0,1280,720,grad(0,0,0,720,'#231323','#801d29','#370d23'))
 push(675,390,t*.06,1,.56);lotus(0,0,690,35,.46);lotus(0,0,384,21,.46);pop()
 for(let d of [-1,1]){
 let a=clamp(t/1.31),x=640+d*(113+89*a),y=398+d*51-605*(1-a)**2-122*Math.abs(sin(a*PI*2))*(1-a)
 e(x+9,431+d*51,114,48,'#230c19ab')
 push(x,y,d*(a*6.7-.22)+(d<0?.57:0),1,.86)
 p('M-78 58L-76 110H82L80 57Z','#ad623e')
 p('M-78 -86H78V79H-78Z',grad(-80,-80,80,80,'#ffe9b2','#c78956'),bronze,5)
 for(let i of [-1,1])for(let j of [-1,1])e(i*43,j*43,13,14,ink,bronze,2);for(let j of [-1,1])e(j*40,93,9,6,ink)
 if(d>0)e(0,0,13,14,ink)
 pop()}
}
function pile(n){
 for(let j=0;j<n;j++)strip(-185,735-j*9,1460,768-j*13,62,65,1.6,j*1.32)
}
function draw(time){
 t=time;c.lineJoin='round';c.lineCap='round';config()
 if(t<2) dice()
 else if(t>=20.35&&t<24.3)god()
 else{
 palace()
 if(t<5)queen(470+144*s(2,5),131,.86+.06*s(2,5))
 else if(t<6.58)queen(513,195,1.86)
 else if(t<8.75)queen(723,301,4.26)
 else if(t<10.75){
 let a=s(8.8,10.62);eye=1-s(8.81,9.69);tilt=6*a;gaze=.63;emotion=-.61
 body('elder',715,300+90*a,2.54,-.07+.09*a,-.05-.29*a,[-207,248,-2.4],[167,236,2.35])}
 else if(t<12.2){queen(282,143,.84);prince(1008,110,.89);pile(1)}
 else if(t<14)prince(850,143,1.72)
 else if(t<16.42)queen(590,322,5.07)
 else if(t<18.67)queen(604,161,1.92)
 else if(t<20.35)queen(692,249,3.13)
 else if(t<26.12)prince(822,180,1.72)
 else if(t<30.18){
 glow(630,178,767,'#ffca58fc')
 push(641,315,t*.36);lotus(0,0,358,28,.77);pop()
 for(let j=0;j<4;j++)strip(-233,418-j*153,1513,500-155*j,69,150,5.1,j*1.56)
 queen(641,279,1.53)
 strip(-224,630,1540,720,92,91,6)
 }else if(t<32.6){prince(878,115,1.56);pile(10)}
 else if(t<35.86){queen(270,141,.83);prince(1000,98,.89);pile(13)}
 else{
 glow(640,271,740,'#ffcf6edf');queen(656,244,2.91)
 let a=s(37.04,37.73);push();c.globalAlpha=a;box(0,392,1280,335,grad(0,392,0,720,'#16081800','#160818f9'));c.textAlign='center';c.fillStyle='#ffe0a3';c.font='68px Baskerville, Georgia';c.letterSpacing='11px';c.fillText('DRAUPADI',640,533);c.font='26px Georgia';c.fillText('VASTRAHARAN',640,579);pop()}
 }
 for(let j=0;j<74;j++){
 let a=(j*184.45+Math.sin(t+j)*31+1330)%1320,y=(j*37.136-t*(28+j%8*6)+5000)%775
 e(a,y,.8+j%3*.6,1+j%4*.6,'#ffd46c93')}
 let g=c.createRadialGradient(640,342,273,640,354,785);g.addColorStop(0,'#17081700');g.addColorStop(1,'#1207198b');box(0,0,1280,720,g)
 c.globalAlpha=1-s(0,.32)*(1-s(39.14,39.98));box(0,0,1280,720,'#080612');c.globalAlpha=1
}
