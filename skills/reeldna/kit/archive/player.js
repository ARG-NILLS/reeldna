// Independent frame clock. Only authored strings reach the canvas.
// Supply local files or data URIs. Use data URIs for origin-clean canvas export.
(() => {
  'use strict';
  const film = document.getElementById('film');
  const c = film.getContext('2d', {alpha: false, willReadFrequently: true});
  const TAU = Math.PI * 2;
  const clamp = x => Math.max(0, Math.min(1, x));
  const ease = x => 1 - (1 - clamp(x)) ** 4;
  const smooth = x => clamp(x) ** 2 * (3 - 2 * clamp(x));
  const lerp = (a,b,x) => a + (b - a) * x;
  const noise = i => (Math.sin(1.732 * i + 73) * 983.19) % 1;
  const defaultColors = {ink:'#191819', paper:'#fffdf7', accent:'#b63016', muted:'#dfdad1'};
  let state, B, titleFace, bodyFace;
  const typeCache = new Map();
  const loadedFonts = [];

  function assetURL(src) {
    const u = new URL(src, document.baseURI);
    if (u.protocol === 'data:' || (u.protocol === 'file:' && !u.host && location.protocol === 'file:') ||
        (['http:', 'https:'].includes(u.protocol) && u.origin === location.origin)) return u.href;
    throw Error('The archive player accepts local assets only');
  }

  async function loadImage(url) {
    const image = new Image();
    image.src = assetURL(url);
    await image.decode();
    return image;
  }

  // Convert the original scan once. Keep the original bytes untouched.
  async function loadPlate(url) {
    const image = await loadImage(url);
    const scale = Math.min(1, 2048 / Math.max(image.naturalWidth, image.naturalHeight));
    const print = document.createElement('canvas');
    print.width = Math.max(1, Math.round(image.naturalWidth * scale));
    print.height = Math.max(1, Math.round(image.naturalHeight * scale));
    const g = print.getContext('2d', {willReadFrequently:true});
    g.imageSmoothingQuality = 'high';
    g.filter = 'grayscale(1) contrast(1.23) brightness(1.1)';
    g.drawImage(image, 0, 0, print.width, print.height);
    return print;
  }

  async function loadFont(url, name, fallback) {
    if (!url) return fallback;
    const face = await new FontFace(name, 'url(' + JSON.stringify(assetURL(url)) + ')').load();
    document.fonts.add(face);
    loadedFonts.push(face);
    return name;
  }

  function luminance(color) {
    c.fillStyle = color;
    const hex = c.fillStyle.replace('#', '');
    if (hex.length !== 6) throw Error('Supply opaque brand colors');
    return [0.2126, 0.7152, 0.0722].reduce((sum, weight, i) => {
      const x = parseInt(hex.slice(i*2,i*2+2),16) / 255;
      return sum + weight * (x < 0.04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
    }, 0);
  }

  function contrasting(bg) {
    const light = luminance(bg) + .05;
    const score = color => Math.max(light/(luminance(color)+.05), (luminance(color)+.05)/light);
    return score(B.ink) > score(B.paper) ? B.ink : B.paper;
  }

  window.prepare = async config => {
    state = null;
    typeCache.clear();
    for (const face of loadedFonts.splice(0)) document.fonts.delete(face);
    film.width = config.width || 1080;
    film.height = config.height || 1920;
    const fps = config.fps || 30, shots = config.shots;
    if (!(fps > 0) || !shots?.length) throw Error('Missing shots or invalid frame rate');
    let end = 0;
    for (const shot of shots) {
      if (shot.start_frame !== end || !Number.isInteger(shot.end_frame) || shot.end_frame <= end)
        throw Error('Shots must be contiguous half-open frame ranges starting at 0');
      end = shot.end_frame;
    }
    B = {...defaultColors, ...config.brand};
    for (const key of Object.keys(defaultColors))
      if (!B[key] || !CSS.supports('color', B[key])) throw Error('Invalid brand color ' + key);
    const logo = B.logo_url ? await loadImage(B.logo_url) : null;
    titleFace = await loadFont(B.font_url, 'ArchiveDisplay', 'Arial');
    bodyFace = await loadFont(B.body_font_url, 'ArchiveBody', 'Arial');
    const plates = new Map();
    for (const shot of shots) {
      if (!shot.image_url) throw Error('Shot is missing its approved image');
      if (!plates.has(shot.image_url)) plates.set(shot.image_url, await loadPlate(shot.image_url));
    }
    const bezier = B.motion?.bezier || [.19, .95, .39, 1];
    state = {fps, shots, end, logo, plates, bezier, outro:config.outro_frames || 0};
    return {frames:end + state.outro, images:plates.size};
  };

  function local(x,y,angle,scale,fn) {
    c.save();
    c.translate(x,y);
    c.rotate(angle);
    c.scale(scale,scale);
    fn();
    c.restore();
  }
  function rect(x,y,w,h,color,r=0) {
    c.fillStyle = color;
    c.beginPath(); c.roundRect(x,y,w,h,r); c.fill();
  }
  function dot(x,y,r,color) {
    c.fillStyle = color;
    c.beginPath(); c.arc(x,y,r,0,TAU); c.fill();
  }
  function line(x1,y1,x2,y2,w,color) {
    c.strokeStyle = color; c.lineWidth = w;
    c.beginPath(); c.moveTo(x1,y1); c.lineTo(x2,y2); c.stroke();
  }
  function star(x,y,r,angle,color) {
    local(x,y,angle,r,()=>{
      for (let j=0;j<6;j++) {
        c.rotate(TAU/12);
        rect(-.069,-1,.138,2,color);
      }
    });
  }
  function dial(x,y,r,t,color) {
    local(x,y,t*.12,1,()=>{
      c.strokeStyle=color; c.lineWidth=1.75;
      c.beginPath(); c.arc(0,0,r,0,TAU); c.stroke();
      for (let i=0;i<60;i++) {
        c.rotate(TAU/60);
        line(0,r+6,0,r+(i%5 ? 11 : 21),i%5 ? 1.4 : 2,color);
      }
    });
  }
  function loop(x,y,rx,ry,angle,p,color) {
    local(x,y,angle,1,()=>{
      c.lineCap='round';
      c.strokeStyle=color;
      for(let j=0;j<2;j++) {
        c.lineWidth=j ? 4 : 10;
        c.beginPath();
        for(let i=0;i<=100*clamp(p);i++){
          const a=TAU*i/92 - 1.8 - .12*j;
          c.lineTo(rx*Math.cos(a)+3*Math.sin(a*5)+j*6,ry*Math.sin(a)+4*Math.sin(a*2)-j*4);
        }
        c.stroke();
      }
    });
  }
  function brush(w,h,color,p) {
    const xs=-w/2, right=xs+w*p;
    c.beginPath();
    for(let j=0;j<=36;j++) c.lineTo(xs+w*p*j/36,-h/2+4*noise(j));
    for(let j=0;j<=39;j++) c.lineTo(right-9*noise(40+j),h*(j/39-.5));
    for(let j=36;j>=0;j--) c.lineTo(xs+w*p*j/36,h/2+5*noise(89+j));
    for(let j=39;j>=0;j--) c.lineTo(xs+9*noise(145+j),h*(j/39-.5));
    c.closePath(); c.fillStyle=color; c.fill();
    for(let j=1;j<=22;j++){
      const y=(j%2?-1:1)*(h/2+8*noise(j));
      line(xs+18*noise(j),y,right+22*noise(j+9),y+3*noise(99-j),1+Math.abs(2*noise(j)),color);
    }
  }

  // Fit using the loaded typeface and measured glyph widths. Reuse identical
  // line breaks through the shot so moving content cannot cause reflow.
  function setFont(size,face) {
    c.font = (face==='Arial'?'bold ':'') + size+'px '+face;
    c.letterSpacing = -(face===titleFace ? .034 : .014)*size+'px';
    c.textAlign='center'; c.textBaseline='middle';
  }
  function fit(text,maxW,maxH,maxSize,face=titleFace) {
    const key=JSON.stringify([text,maxW,maxH,maxSize,face]);
    if(typeCache.has(key)) return typeCache.get(key);
    let result;
    for(let size=maxSize;size>=8;size-=2){
      setFont(size,face);
      let rows=[];
      for(const line of String(text).trim().split(/\n/)){
        let row='';
        for(const word of line.trim().split(/\s+/)){
          const test = row ? row+' '+word : word;
          if(row && c.measureText(test).width > maxW) { rows.push(row); row=word; }
          else row=test;
        }
        if(row) rows.push(row);
      }
      const width=Math.max(0,...rows.map(s=>c.measureText(s).width));
      const leading=size*(face===titleFace ? 1.05 : 1.16);
      if(width<=maxW && leading*rows.length<=maxH){
        result={size,rows,width,height:leading*rows.length,leading,face};
        break;
      }
    }
    if(!result) throw Error('Shorten copy to fit the portrait layout');
    typeCache.set(key,result);
    return result;
  }
  function printText(layout,x,y,fg) {
    setFont(layout.size,layout.face);
    c.fillStyle=fg;
    layout.rows.forEach((row,i)=>c.fillText(row,x,y+(i-(layout.rows.length-1)/2)*layout.leading));
  }
  function caption(text,fg,bg) {
    if(!text) return;
    const plan=fit(text,741,171,55,bodyFace), w=plan.width+52, h=plan.height+30;
    rect(540-w/2,1333-h/2,w,h,bg,20);
    printText(plan,540,1334,fg);
  }
  function band(text,y,t,color) {
    const plan=fit(text,696,129,122);
    local(540,y,-.056,1,()=>{
      const w=Math.max(365,plan.width+84);
      const p=curve((t+.14)/.39);
      brush(w,plan.height+29,color,p);
      if(p>.83){
        c.globalAlpha=clamp((p-.83)/.15);
        printText(plan,0,0,contrasting(color));
      }
    });
  }
  function title(shot,t,fg,text=shot.headline) {
    const head=fit(text||'',769,shot.kicker?135:178,126);
    const y=(shot.kicker ? 421 : 392)+18*(1-ease((t+.06)/.36));
    if(shot.kicker) printText(fit(shot.kicker,734,49,42,bodyFace),540,312,fg);
    printText(head,540,y,fg);
  }
  function split(text) {
    const words=String(text||'').trim().split(/\s+/);
    if(words.length<2) return ['',words[0]];
    let best=1, balance=Infinity;
    for(let i=1;i<words.length;i++){
      const score=Math.abs(words.slice(0,i).join(' ').length-words.slice(i).join(' ').length);
      if(score<balance) {balance=score; best=i;}
    }
    return [words.slice(0,best).join(' '),words.slice(best).join(' ')];
  }
  function crop(image,x,y,r,focus,zoom=1,angle=0) {
    const scale=Math.max(2*r/image.width,2*r/image.height)*zoom;
    const w=image.width*scale,h=image.height*scale;
    const dx=Math.max(r-w,Math.min(-r,-w*focus[0]));
    const dy=Math.max(r-h,Math.min(-r,-h*focus[1]));
    local(x,y,angle,1,()=>{
      c.beginPath(); c.arc(0,0,r,0,TAU); c.clip();
      rect(-r,-r,2*r,2*r,B.paper);
      c.drawImage(image,dx,dy,w,h);
    });
    const u=dx+focus[0]*w,v=dy+focus[1]*h;
    return [x+u*Math.cos(angle)-v*Math.sin(angle),y+v*Math.cos(angle)+u*Math.sin(angle)];
  }


  // Time-independent solve of a cubic-bezier for arbitrary seek order.
  function curve(value) {
    const [x1,y1,x2,y2]=state.bezier;
    const s=clamp(value);
    if(s===0||s===1) return s;
    const sample=(a,b,t)=>3*a*t*(1-t)**2+3*b*t*t*(1-t)+t**3;
    let low=0, high=1;
    for(let i=0;i<15;i++){
      const t=(low+high)/2;
      if(sample(x1,x2,t)<s) low=t;
      else high=t;
    }
    return sample(y1,y2,(low+high)/2);
  }
  function seconds(key, fallback) {
    const ms=B.motion?.[key];
    return Number.isFinite(ms)&&ms>0 ? ms*.001 : fallback;
  }
  function echo({shot,image,focus,t,p,incoming,transition,fg,bg,mark}) {
    const [top,bottom]=split(shot.headline);
    const y=848, open=curve((p-.28)/.29);
    const r=327+16*incoming-51*open;
    for(const sign of [-1,1]) {
      const reveal=curve((p-(sign===1?.41:.29))/.28);
      if(reveal===0) continue;
      const x=540+sign*lerp(793,465,reveal);
      const radius=169+26*reveal;
      dot(x,y,radius+9,fg);
      crop(image,x,y,radius,focus,1.64+p*.14,sign*.12);
    }
    dot(540,y,r+12,bg);
    crop(image,540,y,r,focus,1.39+.19*incoming+.12*p,.044*(incoming-1));
    dial(540,y,r+11,t,fg);
    star(279-15*open,647+35*open,66,.32+.85*p,mark);
    title(shot,t,fg,top);
    band(bottom,1123,(t+.02)*.4/transition,mark);
  }
  function focusScene({shot,image,focus,t,p,incoming,transition,fg,bg,mark}) {
    const r=320+23*incoming;
    const magnify=smooth((p-.34)/.38);
    const [x,y]=crop(image,540,862,r,focus,1.34+.12*incoming+.49*magnify+.04*p);
    dial(540,862,r+11,t,fg);
    const u=curve((t-.18)/seconds('detail_ms',.20));
    const rx=(153-11*magnify)*Math.min(1,(r-Math.hypot(x-540,y-862)+80)/153);
    loop(x,y,rx,rx*.83,-.17,u,mark);
    const side=x>540?-1:1;
    local(x+side*rx,y-34,-side*.11,1,()=>{
      c.lineCap='round';
      const jump=curve((p-.27)/.22);
      if(!jump) return;
      for(let j=-1;j<=1;j++){
        local(0,0,.38*j,1,()=>line(22*side,0,(22+55*jump)*side,0,9,mark));
      }
    });
    title(shot,t,fg);
  }
  function retrieve({shot,image,focus,t,p,incoming,transition,fg,bg,mark,dark}) {
    const cardText=shot.caption||shot.kicker||'';
    const y=792, r=288+28*incoming;
    const originX=540+60*(focus[0]-.5), originY=y+42*(focus[1]-.5);
    const move=curve((t-.15)/transition);
    const h=image.height/image.width;
    if(h<.78) {
      dot(540,y,r,dark?B.paper:B.ink);
      const w=Math.min(838,469/h)*(.91+.09*incoming+.033*p);
      local(540,y-31,(-.034+.014*p),1,()=>{
        rect(-w/2-12,-w*h/2-12,w+24,w*h+24,B.paper);
        c.drawImage(image,-w/2,-w*h/2,w,w*h);
      });
    } else {
      crop(image,540,y,r,focus,1.04+.11*incoming+.13*p);
      dial(540,y,r+12,t,fg);
    }
    title({...shot,kicker:shot.caption?shot.kicker:null},t,fg);
    if(!cardText) return;
    const card=fit(cardText,632,228,71,bodyFace);
    const height=Math.max(206,card.height+96);
    const last=1235-height/2;
    const x=lerp(originX,540,move)+74*Math.sin(move*Math.PI);
    const cy=lerp(originY,last,move)-49*Math.sin(move*Math.PI);
    if(move>0) {
      // Bound the ticket to its own panel; the whole piece lifts out as a layer.
      local(x,cy,lerp(-.17,-.037,move),move,()=>{
        rect(-360+13,-height/2+17,720,height,B.ink);
        rect(-360,-height/2,720,height,B.paper);
        rect(-360,-height/2,720,16,B.accent);
        c.setLineDash([13,9]);
        line(-325,-height/2+45,325,-height/2+45,2,B.ink);
        c.setLineDash([]);
        printText(card,0,20,B.paper_ink||B.ink);
      });
    }
    const u=curve((t-.15-transition)/transition);
    if(u>0) local(819,832,0,1,()=>{
      c.lineCap='round'; c.strokeStyle=mark; c.lineWidth=10;
      c.setLineDash([362*u,500]); c.lineDashOffset=0;
      const destination=last-height/2-806;
      c.beginPath(); c.moveTo(-45,-58); c.bezierCurveTo(124,-96,141,destination-39,68,destination); c.stroke();
      c.setLineDash([]);
      if(u>.86) {
        line(68,destination,70,destination-54,10,mark);
        line(68,destination,120,destination-1,10,mark);
      }
    });
  }
  function match({shot,image,focus,t,p,incoming,fg,bg,mark}) {
    const r=335+9*incoming;
    const left=540, y=854, push=smooth((p-.42)/.5);
    const [x,cy]=crop(image,left,y,r,focus,1.30+.12*incoming+.76*push);
    dial(left,y,r+14,t,fg);
    const open=curve((p-.08)/.4);
    // Pull the viewer's attention from the entire plate to a single detail.
    const focusX=lerp(x,540,push), focusY=lerp(cy,y,push);
    if(open>0) {
      const lensR=145+47*push;
      const xLens=lerp(focusX+164,focusX,open);
      const yLens=lerp(focusY-65,focusY,open);
      const radius=lensR*open;
      dot(xLens,yLens,radius+10,bg);
      crop(image,xLens,yLens,radius,focus,2.73-.37*push);
      loop(xLens,yLens,radius+12,radius+11,-.08,open,mark);
    }
    star(802,1045,67,-.33+.84*p,mark);
    title(shot,t,fg);
  }
  function endCard(n) {
    const t=(n-state.end)/state.fps;
    const bg=B.outro_background||B.ink;
    const fg=contrasting(bg), dark=fg===B.paper;
    const logo=state.logo, duration=state.outro/state.fps;
    const reveal=curve((t+.04)/Math.min(duration*.75,seconds('logo_ms',.98)));
    rect(0,0,1080,1920,bg);
    const y=(B.signature?730:817)+61*(1-reveal);
    if(logo) {
      const z=Math.min(735/logo.naturalWidth,314/logo.naturalHeight)*(.955+.045*reveal);
      const w=logo.naturalWidth*z, h=logo.naturalHeight*z;
      c.drawImage(logo,540-w/2,y-h/2,w,h);
    } else if(B.name) printText(fit(B.name,775,232,123),540,y,fg);
    if(B.signature){
      const p=curve((t-.15)/seconds('entry_ms',.54));
      local(540,1009+32*(1-p),0,1,()=>{
        c.globalAlpha=p;
        printText(fit(B.signature,739,173,62,bodyFace),0,0,fg);
      });
    }
    if(B.cta){
      const u=curve((t-Math.min(duration*.31,.56))/seconds('transition_ms',.36));
      if(u>0) {
        const label=fit(B.cta,737,149,66);
        local(540,1258+(1-u)*24,0,1,()=>{
          c.globalAlpha=u;
          printText(label,0,0,fg);
          c.translate(0,label.height/2+15); line(-label.width/2,0,(u-.5)*label.width,0,6,dark?B.muted:B.accent);
        });
      }
    }
  }

  const modes={echo,focus:focusScene,retrieve,match};
  window.draw = n => {
    if(!state || !Number.isInteger(n) || n<0 || n>=state.end+state.outro)
      throw Error('Call prepare first and request an in-range integer frame');
    if (c.reset) c.reset();
    c.setTransform(film.width/1080,0,0,film.height/1920,0,0);
    c.imageSmoothingEnabled=true;
    c.imageSmoothingQuality='high';
    if(n>=state.end) {
      endCard(n);
      return film;
    }
    const index=state.shots.findIndex(s=>n<s.end_frame);
    const shot=state.shots[index];
    const t=(n-shot.start_frame)/state.fps, p=(n-shot.start_frame)/(shot.end_frame-shot.start_frame);
    const dark=shot.dark??(Boolean(B.dark_first)===(index%2===0));
    const fg=dark?B.paper:(B.paper_ink||B.ink), bg=dark?B.ink:B.paper;
    const mark=dark?B.muted:B.accent;
    const focus=(shot.focus||[.5,.5]).map(clamp);
    const transition=seconds('transition_ms',.36);
    const incoming=curve((t+.025)/seconds('entry_ms',.57));
    const drawShot=Object.hasOwn(modes,shot.motion) ? modes[shot.motion] : focusScene;
    rect(0,0,1080,1920,bg);
    drawShot({shot,image:state.plates.get(shot.image_url),focus,t,p,incoming,transition,fg,bg,mark,dark});
    if(drawShot!==retrieve) caption(shot.caption,bg,fg);
    return film;
  };
})();
