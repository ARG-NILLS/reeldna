// Absolute time, in seconds. Static textures generated once per composition.
const canvas = document.querySelector('canvas'), g = canvas.getContext('2d');
const ink='#07383d', night='#06252e', pine='#07535a', ice='#e5f3dc', gold='#ffb031', sky='#6ccdca';
let seed=58;
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function path(points,c){
  g.fillStyle=c;g.beginPath();points.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill();
}
function disk(x,y,r,c){g.fillStyle=c;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()}
function rect(x,y,w,h,c){g.fillStyle=c;g.fillRect(x,y,w,h)}
function jagged(a,b,r,n){
  if(n<1)return [a];
  const m=[(a[0]+b[0])/2+(rand()-.5)*r,(a[1]+b[1])/2+(rand()-.5)*r];
  return jagged(a,m,r*.56,n-1).concat(jagged(m,b,r*.56,n-1));
}
function peak(x,y,w,h,lit,shade,snow,glacier){
  g.save(); g.translate(x,y);g.scale(w/600,h/600);
  let p=[0,0],left=[-690,625],right=[660,626],m=[-170,630];
  const l=jagged(p,left,167,7),r=jagged(p,right,151,7),s=jagged(p,m,115,7);
  path([...l,left,m,...s.slice().reverse()],lit);
  path([...s,m,right,...r.slice().reverse()],shade);
  for(const [edge,sign] of [[l,-1],[r,1]]){
    const color=sign===-1?snow:glacier;
    const stripe=edge.slice(0,80).map(([a,b],i)=>[a-sign*i*1.05,b+i*rand()*3]);
    path([...edge.slice(0,80),...stripe.reverse()],color);
    for(let i=0;i<72;i+=3){
      const [a,b]=edge[i],dist=35+rand()*300;
      path([edge[i],edge[i+3],[a+dist*(sign<0?-.22:.96),b+dist]],rand()<.5?color:lit);
    }
  }
  for(let i=0;i<85;i+=3){
    const [a,b]=s[i],dist=rand()*190+25;
    path([s[i],s[i+4],[a-.83*dist,b+dist]],snow);
    path([s[i],s[i+2],[a+.4*dist,b+dist]],lit);
  }
  g.restore()
}
function fir(x,y,h,c){
  const w=h*.156;
  rect(x-.024*h,y-h*.67,.048*h,h*.67,c);
  for(let i=0;i<6;i++){
    const yy=y-h+i*h*.117,z=w*(.31+i*.17);
    path([[x,yy],[x-z,yy+h*.29],[x+z,yy+h*.29]],c)
  }
}
const noise=document.createElement('canvas'); noise.width=540;noise.height=960;
const grain=noise.getContext('2d'),buf=grain.createImageData(540,960);
for(let i=0;i<buf.data.length;i+=4){
  buf.data[i]=buf.data[i+1]=buf.data[i+2]=rand()*255;buf.data[i+3]=23
}
grain.putImageData(buf,0,0);
const ease=t=>1-Math.pow(1-Math.max(0,Math.min(1,t)),4);
function type(label,y,size,color,mono=false,x=520){
  g.fillStyle=color;g.textAlign='center';g.font=(mono?'400 ':'700 ')+size+'px '+(mono?'Mono':'Display');
  g.letterSpacing=(mono?3:-size*.045)+'px';g.fillText(label,x,y,810)
}
function insignia(x,y,k,c){
  g.save();g.translate(x,y);g.scale(k,k);
  path([[-105,45],[-37,-52],[-10,-14],[23,-70],[108,45],[68,45],[24,-16],[-11,38],[-36,1],[-67,45]],c);
  disk(82,-46,15,c);g.restore()
}
function cottage(x,y,k){
  g.save();g.translate(x,y);g.scale(k,k);
  rect(-126,-167,230,173,'#b84a24');rect(-7,-206,27,84,ink);
  path([[85,6],[170,-214],[254,6]],night);
  path([[-194,0],[-85,-221],[181,-221],[82,0]],'#f66124');
  for(let i=0;i<16;i++)path([[-84+i*16,-219],[-79+i*16,-219],[-179+i*16,0],[-184+i*16,0]],'#df4820');
  path([[-200,-2],[-89,-229],[181,-229],[268,6],[250,6],[175,-210],[-80,-210],[-185,-2]],ice);
  rect(144,-83,50,89,gold);rect(166,-83,4,90,ink);rect(144,-57,50,5,ink);
  g.restore();
}
function draw(t){
  seed=177;const s=t<3?0:t<5?1:t<7?2:t<9?3:4,u=t-[0,3,5,7,9][s],v=u/[3,2,2,2,3][s];
  const dark=s===2||s===4;
  const bg=g.createLinearGradient(0,0,0,1400);
  bg.addColorStop(0,dark?night:sky);bg.addColorStop(.76,dark?'#156271':'#fff0bd');bg.addColorStop(1,dark?'#ef9651':gold);
  rect(0,0,1080,1920,bg);
  if(dark) for(let i=0;i<150;i++)disk(rand()*1080,rand()*950,rand()*2.4+.4,ice);
  const sx=[700,520,760,530,540][s],sy=[1030,1175,900,1300,1140][s]-v*(s===3?188:125);
  disk(sx,sy,[251,350,150,412,256][s],s===2?ice:gold);
  for(let i=0;i<15;i++){
    let x=rand()*1610-350+v*40,y=720+rand()*486;
    path([[x,y],[x+rand()*360,y-10],[x+70,y+5]],'#fffbdb80')
  }
  g.save();
  const zoom=[1+.071*v,1.25-.12*v,1.06+.08*v,1.65-.32*v,1.08-.08*v][s];
  g.translate(540+[0,180,-120,-32,0][s]*(.5-v),1100+[0,107,0,118,26][s]);
  g.scale(zoom,zoom);g.translate(-540,-1100);
  peak(0,929,632,538,'#7bb4a9','#498e91',ice,'#98cfc3');
  peak(1020,915,700,670,'#7bb4a9','#498e91',ice,'#98cfc3');
  peak(s===2?217:444,s===1?925:813,733,755,'#439ba3','#155566',s===2?'#a4deda':'#fff6ce','#7bbdc0');
  peak(884,1138,559,392,'#286675','#104655','#a3d8cd','#4f8f90');
  rect(-550,1465,2220,1270,pine);
  g.restore();
  for(let j=0;j<3;j++){
    const col=[pine,ink,night][j],offset=(v-.5)*(40+j*89)*(s===1?-1:1);
    const base=(x)=>1320+157*j+Math.sin(x*.003+j*3.85)*105+(s===2?0:105);
    let edge=[];
    for(let i=-260;i<1370;i+=8){
      let y=base(i)+rand()*13;
      edge.push([i+offset,y]);
      if(j===0||s===2)fir(i+offset,y+12,25+rand()*(j*60+40),col)
    }
    path([...edge,[1500,2200],[-500,2200]],col);
  }
  if(s===2){
    path([[-10,1340],[266,1316],[450,1362],[1180,1442],[1180,2100],[-10,2100]],night);
    cottage(211-9*v,1326,.63);cottage(464+40*v,1390,1.24);fir(92,1450,340,night);fir(870,1450,530,night);
    path([[675+40*v,1392],[693+40*v,1392],[715,1430],[505,1513],[1170,1870],[1147,2013],[435,1512],[678,1422]],'#c5803e')
  }else{
    for(let i=0;i<14;i++)fir((i<7?-37:846)+rand()*265+(v-.5)*96,2010,410+rand()*490,night);
  }
  // A formation crosses the horizon. Wing beats are offset from the camera move.
  for(let i=0;i<5;i++){
    const x=225+v*450+i*48,y=730+Math.abs(i-2)*23+23*Math.sin(t);
    const f=12*Math.sin(t*5+i);
    path([[x-20,y-f],[x-7,y-5],[x,y],[x+9,y-5],[x+23,y-f],[x,y+6]],dark?ice:ink)
  }
  const fg=dark?ice:ink,dy=65*(1-ease(u/.52));
  if(s!==4){
    insignia(213,310,.48,fg);type('CUMBRE',331,55,fg,false,383);type('PATAGONIA',329,31,fg,true,762);
    rect(141,380,758,2,fg);
  }
  if(s===0){
    type(window.opening[0],523,134,ink);
    type(window.opening[1],655+dy,134,ink)
  }else if(s<4){
    type(['','Tres días.','Dos refugios.','Una cumbre.'][s],572+dy,142,fg);
    for(let i=1;i<4;i++)disk(435+42*i,655,i<=s?10:5,fg);
  }else{
    insignia(522,350,1.12,gold);type('CUMBRE',585+dy,203,ice);
    type('TREKKING EN PATAGONIA',671+dy,38,ice,true);
    const y=1443+97*(1-ease((u-.13)/.52));rect(169,y-74,705,111,gold);
    type('Pedí el itinerario',y,58,night,false,480);
    path([[757,y-44],[805,y-44],[805,y+5],[795,y+5],[795,y-27],[755,y+13],[748,y+6],[788,y-34],[757,y-34]],night)
  }
  g.drawImage(noise,0,0,1080,1920)
}
const clock={t:0};
window.__timelines=window.__timelines||{};
window.__timelines.main=gsap.timeline({paused:true}).to(clock,{t:12,duration:12,ease:'none',onUpdate:()=>draw(clock.t)});
window.addEventListener('hf-seek',e=>draw(e.detail.time));
Promise.all([document.fonts.load('700 120px Display'),document.fonts.load('400 28px Mono')]).then(()=>draw(clock.t));
draw(0);
