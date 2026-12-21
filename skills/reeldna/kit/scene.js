// All coordinates are absolute functions of the presentation timestamp.
const byId=id=>document.getElementById(id);
const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
const transform=(id,s)=>byId(id).setAttribute("transform",s);
const show=(id,on)=>byId(id).style.opacity=on?1:0;
function drawAt(seconds){
  const i=Math.min(4,Math.floor(seconds/3)), t=seconds-3*i;
  const lines=window.reelCopy[i], title=byId('title');
  if(title.dataset.index!==String(i)){
    const [lead,hit]=lines.title.split('|');
    let span=document.createElement('span');span.textContent=hit||'';
    title.replaceChildren(lead+'\n',span);title.dataset.index=i;
    byId('caption').textContent=lines.caption;
    byId('section').textContent=lines.label;
    byId('num').textContent='0'+(i+1)+' / 05';
  }
  const intro=i===0?1:smooth(t/.30);
  title.style.transform='translateY('+((1-intro)*35)+'px)';
  byId('caption').style.opacity=smooth(t/.23);
  byId('line').style.transform='scaleX('+(.04+.96*seconds/15)+')';
  show('choice',i===0);show('diagram',i===1);show('flat',i===2&&!byId('fit'));
  show('field',i===3);show('done',i===4);
  if(i===0){
    transform('key','translate(205 '+(-35*Math.sin(Math.PI*t/1.5))+') rotate('+(60*smooth(t/1.5))+')');
    transform('disc','translate(-205 '+(25*Math.sin(Math.PI*t/1.5))+')');
    transform('target','translate(0 -240) scale('+(.38+.07*smooth(t))+')');
  }
  if(i===1){
    byId('diagram').querySelectorAll('[data-step]').forEach((a,j)=>{
      const u=smooth((t-j*.74)/.54);
      a.style.opacity=.16+.84*u;
      a.querySelectorAll('[data-trace]').forEach(path=>path.style.strokeDashoffset=1000*(1-u));
    });
  }
  if(byId('fit')){show('fit',i===2);if(i===2&&window.fitAt)window.fitAt(t)}
  if(i===2){
    const turn=smooth((t-.14)/.96),drop=smooth((t-1.16)/.71);
    transform('insert','translate(0 '+(-205*(1-drop))+') rotate('+90*(1-turn)+') scale('+(.86+.1*drop)+')');
  }
  if(i===3){
    Array.from(byId('field').children).forEach((el,k)=>{
      const x=k%5-2,y=Math.floor(k/5)-2,d=Math.abs(x)+Math.abs(y);
      const u=smooth((t-d*.19)/.4);
      el.setAttribute('transform','translate('+x*146+' '+y*128+') scale('+(u*(.32+.085*Math.sin(t*4-d)))+') rotate('+60*smooth((t-d*.19)/1.5)+')');
    });
  }
  if(i===4){
    transform('done','scale('+(1.15+.52*smooth(t/.64))+') rotate('+(-60+60*smooth(t/.66))+')');
    byId('check').style.opacity=smooth((t-.64)/.16);
  }
}
const clock={time:0};
const tl=gsap.timeline({paused:true});
tl.to(clock,{time:15,duration:15,ease:'none',onUpdate:()=>drawAt(clock.time)},0);
window.__timelines=window.__timelines||{};
window.__timelines.main=tl;
window.addEventListener('hf-seek',e=>drawAt(e.detail.time));
drawAt(0);
