// An original articulated vinyl toy. All distances are in scene units, +Y up, +Z forward.
import * as T from 'three/webgpu';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const V=(...p)=>new T.Vector3(...p), PI=Math.PI;
function cloth(){
  const canvas=document.createElement('canvas'); canvas.width=canvas.height=512;
  const ctx=canvas.getContext('2d'), data=ctx.createImageData(512,512);
  let n=742;
  const rnd=()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296);
  for(let i=0;i<data.data.length;i+=4){
    const v=Math.round(252-rnd()**3*54);
    data.data.set([v,v,v,255],i)
  }
  ctx.putImageData(data,0,0);
  const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;
  tex.wrapS=tex.wrapT=T.RepeatWrapping;
  return tex;
}
export function makeMarketer(){
  const root=new T.Group();root.name='Mika';
  const yarn=cloth();
  const mat=(color,roughness=.52,metalness=0,extra={})=>new T.MeshStandardMaterial({color,roughness,metalness,...extra});
  const felt=(color)=>mat(color,.88,0,{map:yarn,bumpMap:yarn,bumpScale:.008});
  const skin=mat(0xff855d,.53),blush=mat(0xf35c48),lip=mat(0x8c2532),deep=mat(0x3a0e26),tongue=mat(0xff5466);
  const navy=mat(0x161834,.36),hair=mat(0x251733,.34),strand=mat(0x39244a,.48),gold=mat(0xffb33a,.24,.46);
  const cream=felt(0xfff8df),knit=mat(0xe8e0cd,.77),white=mat(0xfffefa),orange=felt(0xff4119),cuff=felt(0xff572c);
  const violet=mat(0x6842ff,.35),blue=mat(0x3021b6,.32),mint=mat(0x08eea6,.33),sole=mat(0xffecd1,.74);
  const up=V(0,1,0),sphere=new T.SphereGeometry(1,40,24),small=new T.SphereGeometry(1,20,12);
  const group=(p,name,x=0,y=0,z=0)=>{
    const obj=new T.Group();p.add(obj);obj.name=name;obj.position.set(x,y,z);return obj
  };
  function mesh(p,geo,m,x=0,y=0,z=0){
    const o=new T.Mesh(geo,m);o.castShadow=true;o.receiveShadow=true;p.add(o);o.position.set(x,y,z);return o;
  }
  function oval(p,m,x,y,z,w,h,d){
    const o=mesh(p,w<.1?small:sphere,m,x,y,z);o.scale.set(w,h,d);return o;
  }
  function box(p,m,x,y,z,w,h,d,r=.04){
    return mesh(p,new RoundedBoxGeometry(w,h,d,3,r),m,x,y,z)
  }
  function line(p,m,points,r){
    return mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(a=>V(...a))),16,r,8,false),m)
  }
  function ring(p,m,x,y,z,r,t){
    return mesh(p,new T.TorusGeometry(r,t,10,52),m,x,y,z)
  }
  function axis(p,m,a,b,r,s=r,open=false){
    const from=V(...a),to=V(...b),mid=from.clone().lerp(to,.5);
    const o=mesh(p,new T.CylinderGeometry(s,r,from.distanceTo(to),48,1,open),m,...mid.toArray());
    o.quaternion.setFromUnitVectors(up,to.sub(from).normalize());return o;
  }
  // Lathed, softly gathered sleeves, trousers and trims.
  function puff(p,m,a,b,r,profile){
    const from=V(...a),delta=V(...b).sub(from),length=delta.length();
    const curve=profile||[[0,.02],[.01,.46],[.045,.66],[.10,.79],[.24,.94],[.47,1],[.72,.985],[.85,.95],[.90,.91],[.96,.74],[.99,.53],[1,.02]];
    const o=mesh(p,new T.LatheGeometry(curve.map(([y,x])=>new T.Vector2(x*r,y*length)),52),m,...a);
    o.quaternion.setFromUnitVectors(up,delta.normalize());return o;
  }
  const body=group(root,'Posture',0,-.35,0), jacket=group(body,'Bomber',0,.35,0);
  oval(body,orange,0,-.025,0,.466,.283,.371);
  oval(jacket,cream,0,.208,-.065,.611,.663,.462);
  oval(jacket,navy,0,.185,.225,.369,.594,.216);
  for(const s of [-1,1]){
    const panel=oval(jacket,cream,s*.301,.171,.131,.36,.602,.422);
    panel.rotation.z=-s*.121;
    const seam=[[s*.136,-.32,.398],[s*.102,.1,.54],[s*.135,.467,.49],[s*.262,.72,.3]];
    line(jacket,knit,seam,.034);
    line(jacket,white,seam.map(([x,y,z])=>[x-s*.023,y,z+.016]),.014);
    line(jacket,knit,[[s*.325,-.155,.488],[s*.456,-.008,.497],[s*.503,.06,.457]],.021);
    const collar=oval(jacket,cream,s*.306,.679,.097,.287,.218,.343);
    collar.rotation.z=s*.50;
    line(jacket,white,[[s*.221,.637,.461],[s*.24,.468,.553],[s*.23,.338,.575]],.012);
    axis(jacket,gold,[s*.23,.308,.575],[s*.23,.365,.575],.019)
  }
  oval(jacket,knit,0,-.298,0,.525,.137,.422);
  axis(jacket,skin,[0,.543,0],[0,.928,0],.188);
  const patch=box(jacket,navy,.37,.263,.552,.226,.16,.038,.029);patch.rotation.y=.21;
  line(jacket,mint,[[.332,.227,.579],[.336,.305,.579],[.414,.27,.568],[.332,.227,.579]],.013);
  // Cheeks and ear geometry remain independent of the jaw.
  const head=group(jacket,'Head',0,1.205,.035);
  oval(head,skin,0,0,0,.571,.572,.527);
  oval(head,hair,0,.147,-.123,.589,.512,.524);
  for(let i=-8;i<=8;i++){
    const x=i*.06;
    const f=Math.sqrt(1-(x/.593)**2);
    line(head,strand,[[x,.135+.455*f,.014],[x,.148+.51*f,-.127],[x*.92,.125+.489*f,-.325],[x*.71,.22,-.553]],.006)
  }
  for(const s of [-1,1]){
    const bun=group(head,'Bun'+(s+1),s*.377,.125,-.469);
    oval(bun,hair,0,0,-.063,.264,.252,.234);
    for(let i=-3;i<=3;i++){
      const loop=ring(bun,strand,0,.052*i,-.083,.233*Math.sqrt(1-(i/5)**2),.019);
      loop.rotation.set(PI/2,.14,.24);
    }
    ring(bun,violet,0,.00,.083,.181,.033);
    oval(head,skin,s*.549,-.049,-.014,.148,.163,.094);
    oval(head,blush,s*.589,-.046,.062,.071,.088,.025);
    oval(head,gold,s*.589,-.159,.058,.045,.044,.045);
    const ear=ring(head,gold,s*.617,-.264,.043,.11,.016);ear.rotation.y=s*.41;ear.scale.y=1.18;
    const x=s*.232;
    const eye=group(head,'Lid'+(s+1),x,.081,.473);
    eye.rotation.y=s*.459;
    line(eye,navy,[[-s*.104,-.007,.008],[-s*.018,-.031,.012],[s*.073,-.015,.004],[s*.136,.025,-.009]],.018);
    line(eye,navy,[[s*.072,-.01,.003],[s*.126,.001,0],[s*.155,.032,-.007]],.01);
    line(eye,hair,[[-s*.092,.131,-.01],[s*.01,.168,-.035],[s*.092,.144,-.039]],.022);
    const cheek=oval(head,blush,s*.349,-.099,.401,.091,.042,.012);cheek.rotation.y=s*.66;
    for(let i=0;i<3;i++)oval(head,lip,s*(.287+i*.042),-.073+(i%2)*.023,.455-i*.033,.009,.009,.009);
  }
  oval(head,skin,0,-.016,.546,.092,.077,.071);
  const mouth=group(head,'Voice',0,-.199,.488);
  mouth.rotation.x=.3;
  oval(mouth,lip,0,0,.005,.151,.162,.036);
  oval(mouth,deep,0,0,.018,.138,.146,.036);
  oval(mouth,tongue,0,-.088,.042,.089,.047,.015);
  oval(mouth,white,0,.093,.042,.095,.033,.015);
  // Megaphone and grip. Bell is a revolved two-sided shell.
  const arm=group(jacket,'Signal',-.462,.456,.038);
  puff(arm,cream,[.13,.082,-.006],[-.51,-.327,.237],.307);
  puff(arm,cream,[-.439,-.36,.197],[-.371,.315,.627],.297);
  axis(arm,knit,[-.377,.208,.551],[-.356,.341,.64],.179,.162);
  const palm=group(arm,'Grip',-.361,.39,.66);
  oval(palm,skin,0,.021,0,.119,.16,.131);
  const horn=group(palm,'Horn',0,.235,.001);
  horn.rotation.set(.06,.64,-.32);
  box(horn,navy,.055,-.18,0,.104,.348,.114,.042);
  axis(horn,blue,[-.14,0,0],[.355,0,0],.143,.096);
  axis(horn,violet,[-.092,0,0],[.185,0,0],.149,.128);
  axis(horn,mint,[.136,0,0],[.157,0,0],.132);
  const shell=mesh(horn,new T.LatheGeometry([[.125,0],[.147,.113],[.197,.251],[.304,.406],[.386,.481],[.402,.507],[.41,.522],[.391,.532],[.357,.51],[.275,.439],[.159,.285],[.104,.093],[.012,.09]].map(a=>new T.Vector2(...a)),64),white,-.104,0,0);
  shell.rotation.z=PI/2;
  ring(horn,navy,-.631,0,0,.39,.033).rotation.y=PI/2;
  ring(horn,mint,-.637,0,0,.35,.014).rotation.y=PI/2;
  axis(horn,blue,[-.215,0,0],[-.429,0,0],.069,.094);
  axis(horn,mint,[-.432,0,0],[-.447,0,0],.076);
  for(let i=0;i<3;i++)oval(palm,skin,-.03,.11-i*.063,.097,.109,.04,.049);
  oval(palm,skin,.076,.075,-.062,.056,.086,.067);
  // Free arm sweeps behind the torso.
  const free=group(jacket,'Sweep',.462,.448,.005);
  puff(free,cream,[-.117,.085,0],[.551,-.424,-.093],.31);
  puff(free,cream,[.378,-.293,-.079],[1.014,-.717,-.203],.306);
  axis(free,knit,[.878,-.638,-.192],[1.024,-.73,-.201],.187,.155);
  const hand=group(free,'Hand',1.048,-.75,-.205);
  oval(hand,skin,.042,0,0,.138,.079,.105);
  for(let i=0;i<4;i++){
    const a=[.075,-.006,-.073+i*.044],b=[.28-Math.abs(i-1)*.035,.044-i*.033,-.105+i*.067];
    axis(hand,skin,a,b,.036,.025);oval(hand,skin,...b,.026,.026,.026);
  }
  oval(hand,skin,.06,-.08,.075,.038,.107,.034).rotation.z=.59;
  for(let i=0;i<5;i++){
    const k=i*.018;
    axis(free,cream,[.923+k,-.665-k*.62,-.194],[.93+k,-.67-k*.62,-.195],.183-k*.21);
    axis(arm,cream,[-.375,.232+k,.565+k*.71],[-.374,.24+k,.57+k*.71],.185-k*.18);
  }
  const legs=[];
  for(const s of [-1,1]){
    const leg=group(body,'Hip'+(s+1),s*.208,-.018,0);
    const knee=group(leg,'Knee'+(s+1),0,-.647,.023);
    puff(leg,orange,[0,.196,0],[0,-.827,.048],.244);
    puff(knee,orange,[0,.158,.039],[0,-.615,0],.241);
    puff(knee,cuff,[0,-.328,.018],[0,-.608,0],.267);
    axis(knee,white,[0,-.534,0],[0,-.86,0],.127,.115);
    axis(knee,violet,[0,-.615,0],[0,-.646,0],.13);
    const shoe=group(knee,'Shoe'+(s+1),0,-.803,.009);
    box(shoe,white,0,-.009,.071,.402,.312,.694,.148);
    box(shoe,sole,0,-.139,.086,.464,.142,.796,.07);
    box(shoe,knit,0,-.207,.086,.446,.045,.766,.019);
    for(let i=0;i<10;i++)box(shoe,knit,0,-.23,-.238+i*.068,.355,.024,.036,.01);
    box(shoe,violet,0,.052,-.118,.419,.254,.295,.077);
    box(shoe,cuff,0,-.031,.336,.404,.143,.214,.068);
    box(shoe,mint,0,.096,.139,.205,.133,.296,.058).rotation.x=.53;
    for(const side of [-1,1]){
      box(shoe,blue,side*.201,.011,.017,.034,.17,.071,.017).rotation.x=-.43;
      box(shoe,gold,side*.202,.011,.109,.031,.162,.068,.015).rotation.x=-.43;
    }
    for(let i=0;i<4;i++)line(shoe,white,[[-.118,.103-i*.029,.058+i*.059],[0,.19-i*.028,.07+i*.059],[.118,.103-i*.029,.058+i*.059]],.016);
    legs.push({leg,knee,shoe,s})
  }
  const rig=[body,jacket,head,mouth,arm,free,hand,...legs.flatMap(({leg,knee,shoe})=>[leg,knee,shoe])];
  function pose(t,speech=.8){
    const beat=t*PI*2, stride=.5+.5*Math.cos(beat), bounce=Math.sin(beat*2);
    body.position.y=-.35+.036*bounce+.025*Math.sin(beat);
    jacket.rotation.set(.045*Math.sin(beat),.13*Math.sin(beat),-.075-.038*Math.cos(beat));
    head.rotation.set(-.116+.035*bounce,-.155+.088*Math.sin(beat),.112+.046*Math.cos(beat));
    mouth.scale.set(.85+.18*speech,.073+.94*speech,.77+.23*speech);
    arm.rotation.set(.02,.014+.038*Math.sin(beat),-.072-.059*Math.cos(beat));
    free.rotation.set(-.118-.227*Math.sin(beat),.084,.018+.12*Math.cos(beat));
    hand.rotation.z=.092+.184*Math.sin(beat*2);
    for(const {leg,knee,shoe,s} of legs){
      const swing=-s*(2*stride-1),bend=.09+.39*Math.max(0,-s*Math.sin(beat));
      leg.rotation.set(-.48*swing-.135, s*.08,s*(.17+.105*swing));
      knee.rotation.x=bend;
      shoe.rotation.set(.085-.24*swing-bend*.59,-.284+.093*s,.014);
    }
    root.updateMatrixWorld(true);
  }
  function clip(){
    const tracks=[],times=[],keys=rig.map(()=>({q:[],s:[],p:[]}));
    for(let i=0;i<=60;i++){
      const t=i/30;times.push(t);pose(t,.58+.38*Math.cos(t*PI*8));
      rig.forEach((node,j)=>{const k=keys[j]; k.q.push(...node.quaternion.toArray());k.s.push(...node.scale.toArray());k.p.push(...node.position.toArray())});
    }
    rig.forEach((o,j)=>{
      if(o===mouth)tracks.push(new T.VectorKeyframeTrack(o.name+'.scale',times,keys[j].s));
      else tracks.push(new T.QuaternionKeyframeTrack(o.name+'.quaternion',times,keys[j].q));
      if(o===body)tracks.push(new T.VectorKeyframeTrack(o.name+'.position',times,keys[j].p));
    });
    return new T.AnimationClip('Walk_and_announce',2,tracks)
  }
  pose(0);
  return {root,pose,clip};
}
