// Layout in 1080 design pixels. Draw at 1440 x 2560 on a single 30 fps clock.
const movie=document.querySelector('#movie'), gpu=document.querySelector('#gpu');
const g=movie.getContext('2d',{alpha:false}),pi=Math.PI,ink='#111229',violet='#5930c7',mint='#14e39a',white='#fbf9ff';
const clamp=x=>Math.min(1,Math.max(0,x)), ease=x=>1-(1-clamp(x))**4;
function image(src){return new Promise((resolve,reject)=>{const i=new Image();i.onload=()=>resolve(i);i.onerror=()=>reject(Error(src));i.src=src})}
function rect(x,y,w,h,c,r=0){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}
function label(txt,y,size,c=ink,x=540,max=890,mono=false){
  g.font=(mono?'400 ':'700 ')+size+'px '+(mono?'Mono':'Display');
  g.textAlign='center';g.fillStyle=c;g.letterSpacing=(mono?1.4:-size*.049)+'px';
  g.fillText(txt,x,y,max);
}
function backdrop(dark){
  let bg=g.createRadialGradient(350,1280,50,521,1020,1250);
  bg.addColorStop(0,dark?'#342570':'#fcf9ff');bg.addColorStop(.73,dark?'#141431':'#dbdff6');
  bg.addColorStop(1,dark?'#0b0d12':'#c3c7e8');
  rect(0,0,1080,1920,bg)
}
function brand(dark=false){
  g.drawImage(logo,212,275,55,55);
  label('ReelDNA',319,46,dark?white:ink,360,187);
  label('/  SKILL PARA CREAR REELS',314,25,dark?white:ink,665,392,true);
}
function card(pic,x,y,w,turn,r=33){
  g.save();g.translate(x,y);g.rotate(turn);
  let h=w*16/9;
  g.shadowColor='#05032c52';g.shadowOffsetY=23;g.shadowBlur=58;
  rect(-w/2-5,-h/2-5,w+10,h+10,white,r+5);g.shadowColor='transparent';g.shadowOffsetY=0;g.shadowBlur=0;
  g.beginPath();g.roundRect(-w/2,-h/2,w,h,r);g.clip();g.drawImage(pic,-w/2,-h/2,w,h);g.restore();
}
let app,pics,logo;
window.ready=Promise.all([makeReelDNAStage(gpu,'auto'),document.fonts.load('700 110px Display'),document.fonts.load('400 38px Mono'),
  ...['brand.svg','nacar.jpg','pulso.jpg','cumbre.jpg'].map(image)]).then(([studio,a,b,mark,...all])=>{
  app=studio;logo=mark;pics=all;return app.backend;
});
window.frame=async(i,version,amplitude,quality=.985)=>{
  const t=i/30,s=Math.floor(i/90),k=(i%90)/30,unit=movie.width/1080;
  const dark=s===1||s===2;
  g.setTransform(unit,0,0,unit,0,0);backdrop(dark);
  const rise=36*(1-ease(k/.32)),wave=Math.sin(k*pi);
  if(s===0||s===4){
    const zoom=s===0?1.026+.023*k:1.006+.009*k;
    // Prime shadow matrices after any seek, including the rewind for version B.
    for(let pass=0;pass<2;pass++) app.draw(t,s===0?.038:amplitude,{zoom,shot:s,yaw:s===0?-.095+.16*ease(k/.7):-.09});
    g.drawImage(gpu,0,0,1080,1920);
    // Fade the particles behind the copy, without obscuring the model.
    const wash=g.createLinearGradient(0,260,0,666);
    wash.addColorStop(0,'#d5dbf2e6');wash.addColorStop(.73,'#dee2f8cc');wash.addColorStop(1,'#dee2f800');
    rect(0,0,1080,678,wash);
    if(s===0){
      brand();
      label(version==='A'?'¿Otra vez':'¿Y si tu reel ya',465+rise,133,ink);
      label(version==='A'?'de cero?':'tuviera estilo?',593+rise*.6,134,violet);
    }else{
      g.drawImage(logo,169,282+rise,155,155);
      label('ReelDNA',406+rise,147,ink,609,556);
      label('Probalo gratis en GitHub',501+rise,66,violet);
      const z=.97+.03*ease((k-.18)/.22);
      g.save();g.translate(540,579+rise);g.scale(z,z);
      rect(-323,-42,646,84,ink,42);
      label('github.com/ARG-NILLS/reeldna',12,33,white,0,600,true);
      g.restore()
    }
  }else if(s===1){
    brand(true);
    label('Dale 3 referencias',477+rise,109,white);
    label('a ReelDNA.',597+rise,125,mint);
    // These are portfolio samples. Do not use unrelated styles as one reference set.
    for(const j of [0,2,1]){
      const n=j-1,progress=ease((k-j*.08)/.57);
      const w=(j===1?412:342)*(1+.04*progress);
      card(pics[j],540+n*(315*progress+13*wave),1120+(1-progress)*580+Math.abs(n)*36-20*k,w,n*(.242*progress+.015*wave),27)
    }
    label('COLECCIÓN  01   /   EJEMPLOS',1599,28,'#dbd6ff',540,780,true)
  }else if(s===2){
    brand(true);
    const step=k<.98?0:k<1.96?1:2;
    const lines=['Detecta el ritmo,','los cortes','y el color.'];
    label(lines[step],503+22*(1-ease((k-step*.98)/.25)),121,step===2?'#ff694d':white);
    const src=await image('demo/p'+(i-180)+'.jpg');
    card(src,540,1004,452+wave*8,-.03+.02*k);
    const colors=['#ff4325','#fbf7e9','#141414'];
    for(let n=0;n<42;n++){
      const x=124+n*20;
      if(step!==2 && x>259 && x<795) continue;
      if(step===0){
        const a=26+110*(.4+.6*Math.abs(Math.sin(3.5*n)))*Math.exp(-5*(k%.5));
        rect(x,1000-a/2,10,a,mint,5)
      }else if(step===1){
        if(n%3===0)rect(x,963,4,78,white);
        if(n%6===0)rect(x,975,38,48,mint,6)
      }else if(n%14===0){
        g.beginPath();g.arc(179,887+n*8.4,42+5*wave,0,pi*2);
        g.strokeStyle=white;g.lineWidth=4;g.fillStyle=colors[n/14];g.fill();g.stroke()
      }
    }
    rect(185,1476,710,6,'#504a78',3);rect(185,1476,710*k/3,6,mint,3);
    label(['120 BPM','00:03   /   00:04.5   /   00:06','#FF4920    #F7F3E7    #0E0D0D'][step],1554,33,white,540,826,true)
  }else{
    brand();
    label('Cambiá el guion.',462+rise,117,ink);label('Conservá tu estilo.',575+rise,113,violet);
    const pair=await Promise.all(['x','y'].map(prefix=>image('demo/'+prefix+(i-270)+'.jpg')));
    const reveal=ease((k-.35)/.62);
    for(const j of [0,1]){
      g.save();
      if(j===1)g.globalAlpha=1;
      const x=j===0?540-231*reveal:1590-819*reveal;
      card(pair[j],x,1090,425+(1-reveal)*68,(j-.5)*.055*reveal);
      rect(x-51,1430,102,65,ink,32);
      label(j?'B':'A',1477,43,white,x);
      g.restore();
    }
  }
  // A curved, two-colour wipe leads the eye into the next angle.
  if(s>0&&s<4&&k>2.76){
    const q=(k-2.76)/.24;
    g.save();g.translate(-860+q*2110,1010);g.rotate(.23);
    rect(-380,-1500,735,3000,violet);rect(-262,-1500,535,3000,mint);
    g.restore()
  }
  return movie.toDataURL('image/jpeg',quality).split(',')[1];
}
