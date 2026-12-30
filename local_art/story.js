// Original local vector stage. Symbols, staging, motion and lighting come from plan.json.
const c=document.querySelector('canvas').getContext('2d')
const {sin,cos,PI}=Math,TAU=PI*2
const schemes={
 ember:['#211429','#72333a','#ef6a33','#ffca71','#85cfe3'],
 tide:['#07182e','#114268','#209aa8','#9ce6cd','#ffd287'],
 gold:['#281828','#824426','#e89e3d','#ffdf87','#74dae3'],
 dusk:['#18132d','#47346b','#ad649e','#ffc5ab','#89ddff'],
 forest:['#0c2330','#245254','#459879','#cbefac','#ffbb64']
}
const [ink,shade,middle,bright,accent]=schemes[storyboard.style.palette]
const ivory='#fff3d5', blue='#12243d', copper='#ac4a2c'
let time
function start(x,y,a=0,w=1,h=w){c.save();c.translate(x,y);c.rotate(a);c.scale(w,h)}
function end(){c.restore()}
function fill(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function oval(x,y,r,h,col,edge,width=3){
 c.beginPath();c.ellipse(x,y,r,h,0,0,TAU)
 if(col){c.fillStyle=col;c.fill()}
 if(edge){c.strokeStyle=edge;c.lineWidth=width;c.stroke()}
}
function path(s,col,edge,width=3){
 const p=new Path2D(s)
 if(col){c.fillStyle=col;c.fill(p)}
 if(edge){c.strokeStyle=edge;c.lineWidth=width;c.stroke(p)}
}
function line(s,col,w=3){path(s,null,col,w)}
function gradient(x,y,a,b,...colors){
 const g=c.createLinearGradient(x,y,a,b)
 colors.forEach((v,j)=>g.addColorStop(j/(colors.length-1),v))
 return g
}
function glow(x,y,r,col){
 const g=c.createRadialGradient(x,y,0,x,y,r)
 g.addColorStop(0,col+'ad');g.addColorStop(1,col+'00')
 fill(x-r,y-r,2*r,2*r,g)
}
function spin(n,fn){for(let i=0;i<n;i++){start(0,0,TAU*i/n);fn(i);end()}}
function ray(r,n=5){
 let s=''
 for(let i=0;i<n*2;i++){
  let k=i%2?r*.41:r
  s+=(i?'L':'M')+(k*sin(i*PI/n))+' '+(-k*cos(i*PI/n))
 }
 path(s+'Z',bright,ivory,3)
}
function sprig(x,y,a,size){
 start(x,y,a,size)
 path('M0 0 Q-42 -32 0 -84 Q39 -45 0 0Z',gradient(0,0,0,-80,shade,accent),ink,2)
 line('M0 0V-63M0 -39L-11 -49M0 -26L11 -40',bright,1.4);end()
}
function tree(){
 path('M-30 94Q0 50 -9 13L-48 -47L-6 -14L-2 -96L11 -2L55 -53L17 18Q6 53 30 94Z',shade,ink,4)
 for(let i=-3;i<=3;i++)sprig(i*12,-22-32*cos(i*.55),i*.49+.06*sin(time*3+i),.72)
}
function mountain(){
 path('M-139 75L-59 -30L-37 -9L4 -108L48 -25L69 -48L139 75Z',gradient(0,-110,0,75,bright,middle,shade),ink,3)
 path('M4 -108L-5 -22L32 75H139L69 -48L48 -25Z',shade)
 path('M-27 -36L4 -108L37 -45L15 -58L2 -42L-11 -64Z',ivory)
}
function scene(name){
 const drift=sin(time*.44)*45
 fill(-400,-300,2100,1400,gradient(0,0,0,740,ink,shade,middle,ink))
 glow(880+drift,388,486,bright)
 if(name==='space'){
  fill(-400,-300,2100,1400,gradient(0,0,1200,600,'#040921',ink,shade))
  glow(1240,615,732,middle)
  for(let i=0;i<320;i++)oval((i*374.9+time*4)%1700-180,i*i*35.91%987-90,1+i%2,.94,ivory)
  for(let i=0;i<5;i++)oval(650,330,390+i*151,133+i*107,null,accent+'44',1)
  return
 }
 for(let layer=0;layer<3;layer++){
  const col=[middle,shade,ink][layer]
  for(let i=-2;i<15;i++){
   start(i*129+(1+layer)*drift,480+54*layer,0,1+.1*layer)
   const h=50+(i*19+layer*381)**2%214
   if(name==='city'){
    fill(-81,-h,137,h+250,col);fill(-33,-h-27,56,28,col)
    for(let j=20;j<h;j+=24)for(let a=0;a<5;a++)if((j+a+i)%3)fill(-67+23*a,-h+j,9,9,bright+'80')
   }else if(name==='forest'){
    fill(-17,-900,36,1020,col)
    path('M0 -260L-141 -370L-16 -306 M0 -93L134 -217L0 -140',col)
    for(let j=0;j<6;j++)oval(67*sin(i*j),-480+h-j*34,98,107,col)
   }else if(name==='mountains'){
    path('M-133 230L-84 0L11 -'+h+'L172 239Z',col)
   }else if(name==='desert'){
    oval(60,138+105*sin(i*.7+layer+time*.06),254,190,col)
   }
   end()
  }
 }
 if(name==='court'){
  for(let i of [-3,-2,-1,1,2,3]){
   start(640+237*i,0,0,.46+Math.abs(i)*.24,1)
   fill(-40,-180,80,728,gradient(-40,0,40,0,ink,shade,middle,shade,ink))
   for(let j of [54,74,423,444,524])fill(-55,j,110,13,gradient(-55,0,55,0,copper,bright,shade))
   for(let j=0;j<8;j++)fill(-32+j*9,88,3,333,ink+'66')
   end()
  }
 }else if(name==='sea'){
  for(let k=0;k<8;k++){
   let s='M-500 950'
   for(let i=-10;i<=40;i++)s+='L'+(50*i)+' '+(430+42*k+14*sin(i*.72+time*1.4+k))
   path(s+'V950Z',k%2?shade:ink,accent+'88',2)
  }
 }else if(name==='workshop'){
  fill(-200,-150,1800,1080,ink+'ae')
  for(let i=-4;i<27;i++)line('M'+(i*62)+' -90v970 M-100 '+i*62+'h1630',accent+'26',1)
 }
 if(name!=='sea'){
  fill(-200,552,1800,440,gradient(0,552,0,720,shade,ink))
  for(let i=-8;i<=8;i++)line('M640 534 L'+(640+i*370)+' 810',bright+'30',2)
  for(let i of [554,579,632,738])fill(-200,i,1800,2,bright+'40')
 }
}
function icon(symbol,x,y,r,turn=0,opacity=1){
 start(x,y,turn,r);c.globalAlpha*=opacity
 let metal=gradient(-80,-50,85,45,copper,bright,ivory,middle,copper)
 switch(symbol){
 case 'gear':case 'wheel':
  spin(symbol==='gear'?12:9,()=>{
   if(symbol==='gear')fill(-12,-104,24,35,bright)
   fill(-5,-82,10,81,metal)
  })
  oval(0,0,79,79,null,metal,17);oval(0,0,27,27,metal,ink,4);oval(0,0,10,10,ink);break
 case 'sun':
  glow(0,0,235,bright);start(0,0,time*.13)
  spin(28,i=>line('M0 -78V-'+(i%2?100:114),bright,3));end()
  oval(0,0,79,79,gradient(0,-80,0,80,ivory,bright,'#f47d2f'),ivory);break
 case 'moon':case 'planet':
  oval(0,0,85,85,gradient(-48,-81,40,83,ivory,accent,shade,ink),accent)
  if(symbol==='moon'){
   for(let j=0;j<10;j++)oval(52*cos(j*4),53*sin(j*2),5+j,3+j,ink+'42')
  }else{
   start(0,0,-.27);oval(0,0,139,27,null,bright,9);end()
  }break
 case 'star':glow(0,0,150,bright);ray(105);break
 case 'cloud':
  for(let i=-2;i<=2;i++)oval(38*i,12-26*cos(i*1.6),48,47,ivory)
  for(let i=-2;i<3;i++)line('M'+(i*34)+' '+(71+14*sin(6*time+i))+'l-8 22',accent,6)
  break
 case 'water':
  path('M0 -111Q-137 63 0 95Q143 67 0 -111Z',gradient(-74,0,82,0,blue,accent,ivory),ivory)
  line('M-41 12Q-55 47 -17 68',ivory,6);break
 case 'tree':tree();break
 case 'seed':
  oval(0,36,44,61,metal,ink);sprig(2,-19,.55,.9);sprig(-2,-16,-.45,.61);break
 case 'mountain':mountain();break
 case 'boat':
  path('M-124 24H119L69 75H-77Z',shade,bright,6);line('M-7 -108V27',bright,6)
  path('M0 -100Q96 -12 102 11H0Z',ivory);path('M-14 -74L-87 9H-14Z',accent);break
 case 'book':
  for(let d of [-1,1]){start(0,0,0,d,1)
   path('M0 -61Q40 -86 110 -66V75Q42 56 0 81Z',ivory,shade,6)
   for(let j=0;j<6;j++)line('M15 '+(j*17-40)+'q32 -11 76 -4',shade,3)
   end()}break
 case 'heart':
  path('M0 89C-230 -65 -51 -131 0 -49C54 -131 220 -63 0 89Z','#f64850',bright,4);break
 case 'magnet':
  line('M-61 -87V19A61 61 0 0 0 61 19V-87','#d93e45',45)
  for(let i of [-1,1])fill(i*61-23,-91,46,34,ivory);break
 case 'arrow':
  path('M-117 -1L-137 -32L-86 -28L-53 -6H71V-27L131 0L71 28V6H-53L-86 31H-137Z',metal,ink);break
 case 'rocket':
  start(0,0,.55);path('M-35 32L-68 92L0 68L68 92L35 32Z',middle)
  path('M0 -120Q-61 -61 -29 76H29Q61 -61 0 -120Z',ivory,ink)
  oval(0,-18,22,22,accent,shade,5)
  path('M-18 78L0 '+(133+14*sin(34*time))+'L18 78Z',bright);end();break
 case 'shield':path('M0 -97L85 -71Q82 54 0 102Q-82 54 -85 -71Z',gradient(-80,0,85,0,shade,blue,middle),bright,9);ray(56);break
 case 'atom':
  for(let j=0;j<3;j++){start(0,0,PI*j/3);oval(0,0,113,38,null,accent,4);oval(113*cos(time*3+j),38*sin(time*3+j),11,11,bright);end()}
  glow(0,0,76,accent);oval(0,0,23,23,ivory);break
 case 'crown':path('M-83 54L-105 -56L-50 -9L0 -92L50 -9L105 -56L83 54Z',metal,ink,4);oval(0,2,15,22,copper,ivory);break
 case 'lightning':glow(0,0,128,bright);path('M7 -113L-67 15H-9L-33 113L71 -26H16L60 -113Z',bright,ivory);break
 case 'flower':spin(10,()=>oval(0,-51,22,49,gradient(0,-101,0,-17,ivory,accent,shade),ink,2));oval(0,0,31,31,bright);break
 case 'clock':
  oval(0,0,95,95,ink,metal,9);spin(12,()=>line('M0 -74V-84',ivory,4))
  for(let j of [1,2]){start(0,0,time*j);line('M0 10V-'+(36*j),bright,8);end()}break
 case 'fire':
  glow(0,0,154,bright)
  for(let i of [1,.65,.32]){start(0,74,.083*sin(time*7),i)
   path('M0 0Q-104 -11 -67 -115L-37 -91Q9 -135 -12 -190Q78 -99 63 -51Q95 -19 0 0Z',i===1?'#e74322':i>.5?bright:ivory);end()}break
 case 'bird':
  for(let d of [-1,1]){start(0,0,0,d,.72+.49*sin(7*time))
   path('M0 20Q36 -89 129 -65Q56 -38 6 34Z',ivory,shade);end()}oval(0,16,12,27,ivory);break
 }
 end()
}
function actor(role,u){
 const step=sin(u*TAU*2),reach=sin(PI*u),skin='#ca8055'
 start(185+65*u,359+6*step)
 oval(0,202-6*step,127,17,ink+'aa')
 for(const d of [-1,1]){
  let foot=d*(33+27*step),knee=d*37+17*cos(TAU*2*u),floor=194-Math.max(0,d*22*cos(TAU*2*u))
  line('M'+d*25+' 63 L'+knee+' 133 L'+foot+' '+floor,blue,32)
  line('M'+foot+' '+floor+'h29',ink,21)
 }
 path('M-44 -53L18 -71L51 -33L35 36L72 108Q-42 138 -99 105L-42 11Z',gradient(-76,0,59,0,shade,middle,ink),bright,4)
 path('M-52 -49Q-99 23 '+(-152+29*step)+' 85L-71 44L9 -43Z',shade,bright)
 line('M-48 42H38',bright,9)
 start(4,-96,-.11*reach)
 path('M-39 -21Q0 -69 39 -24L45 -8L55 1L42 7L35 30L12 42L-35 22Z',skin,ink,4)
 path('M-36 24Q-82 -20 -34 -49Q18 -73 45 -31L-4 -20L-10 15Z',ink)
 line('M19 -10L38 -12',ink,5);oval(32,-5,4,5,ink);oval(-5,16,6,7,bright)
 if(role==='ruler')icon('crown',0,-47,.51)
 if(role==='warrior')path('M-48 3Q-59 -81 11 -58L56 -20H-11V10Z',bright,ink)
 if(role==='traveler')path('M-55 -18L-32 -59H18L62 -22Z',middle,ink)
 end()
 for(let d of [-1,1]){
  let a=d<0?-20-45*step:104+42*reach,b=d<0?77:-7-58*reach
  let q='M'+(d*32)+' -35L'+(d*59+9*step)+' 28L'+a+' '+b
  line(q,ink,32);line(q,skin,21);oval(a,b,14,14,skin,bright,4)
  if(d>0&&role==='archer'){start(a,b);path('M0 -96Q59 0 0 96L-21 0Z',null,bright,5);end()}
  if(d<0&&role==='warrior')icon('shield',a,b,.67)
 }
 end()
}
function draw(t){
 time=t;c.lineJoin='round';c.lineCap='round'
 let v=storyboard.beats.find(b=>t<b.end)||storyboard.beats.at(-1)
 const u=Math.min(1,Math.max(0,(t-v.start)/(v.end-v.start)))
 const w=u*u*(3-2*u),power={flowing:1,dramatic:1.5,measured:.62}[storyboard.style.motion]
 const wave=sin(TAU*u)*power, camera=v.shot==='close'?1.21:v.shot==='track'?1.1:1.01
 const actorOn=v.actor!=='none'
 start(640+(v.shot==='track'?45-90*w:0),340,0,camera+.02*w)
 c.translate(-640,-340)
 scene(v.stage)
 if(actorOn)actor(v.actor,w)
 start(actorOn?758:640,294+6*wave)
 let x=175,y=0,S=1.19
 switch(v.action){
 case 'meet':x=318-192*w;y=49*wave;break
 case 'split':x=56+218*w;y=35*wave;break
 case 'chase':x=122;y=48*wave;c.translate(-216+432*w,0);break
 case 'orbit':
  icon(v.subject,0,0,1.38,-.16*t)
  icon(v.other,231*cos(TAU*u),121*sin(TAU*u),.69+.14*sin(TAU*u),u);break
 case 'rise':y=149-268*w;break
 case 'fall':y=-133+254*w*w;break
 case 'spin':x=162;y=18*wave;break
 case 'reveal':case 'transform':
  glow(0,0,256*sin(PI*u)+1,bright)
  icon(v.subject,-130*w,0,1.64-.83*w,-.14*wave,1-w)
  icon(v.other,70*(1-w),0,.45+1.11*w,.08*wave,w)
  break
 case 'eclipse':
  icon('sun',0,0,1.71)
  const offset=617*(w-.5)
  glow(0,0,220,bright)
  oval(offset,4,132,132,'#090f1c',ivory,1.7)
  break
 }
 if(!['reveal','orbit','transform','eclipse'].includes(v.action)){
  const r=v.action==='spin'?TAU*w:.083*wave
  icon(v.subject,-x,y,S,r);icon(v.other,x,-y,S*.9,-r)
 }
 end();end()
 const density=Math.min(85,25+storyboard.metrics.median_frame_change*3)
 for(let i=0;i<density;i++){
  let x=(i*189.4+t*21)%1280,y=(i*129.5-t*(14+i%7)+1000)%750
  oval(x,y,1.3,1.7,bright+'8f')
 }
 fill(0,510,1280,210,gradient(0,510,0,715,ink+'00',ink+'ef'))
 const fade=Math.max(0,1-t/.29,(t-39.46)/.54)
 if(fade){start(0,0);c.globalAlpha=fade;fill(0,0,1280,720,ink);end()}
}
