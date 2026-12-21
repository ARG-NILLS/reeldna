import {THREE as T, createStudio, saveGLB, loadGLB, makeHalo} from '../../skills/reeldna/kit/studio3d/engine.mjs';
import {makeBurst} from '../../skills/reeldna/kit/studio3d/particles/burst.mjs';
import {makeMarketer} from './character.mjs';

const pi=Math.PI;
function feather(){
  const c=document.createElement('canvas');c.width=c.height=192;
  const g=c.getContext('2d'),a=g.createRadialGradient(96,96,0,96,96,96);
  a.addColorStop(0,'rgba(12,9,45,.70)');a.addColorStop(.4,'rgba(30,19,80,.29)');a.addColorStop(1,'rgba(64,64,110,0)');
  g.fillStyle=a;g.fillRect(0,0,192,192);
  return new T.CanvasTexture(c);
}
export async function setup(canvas,backend='auto'){
  const studio=await createStudio(canvas,{backend});
  const {renderer}=studio;
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(44,canvas.width/canvas.height,.1,60);
  const doll=makeMarketer(),act=new T.Group();
  act.add(doll.root);scene.add(act);
  scene.add(new T.HemisphereLight(0xfff4f1,0xd0d3ff,1.15));
  function light(color,intensity,x,y,z){
    const o=new T.DirectionalLight(color,intensity);
    o.position.set(x,y,z);scene.add(o);return o
  }
  const key=light(0xffece0,2.04,-3,5,4);
  key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.009;key.shadow.bias=-.00018;
  Object.assign(key.shadow.camera,{left:-3.5,right:3.5,top:3.6,bottom:-3.6,near:.1,far:15});key.shadow.camera.updateProjectionMatrix();
  light(0x809fff,3.23,3,2,-3);light(0xffd49e,1.5,-3,1,-4);
  const halo=makeHalo({color:0x15d792,accent:0x7452ff,opacity:.58});
  halo.position.set(0,-.42,-1.6);halo.scale.setScalar(2.64);
  const burst=makeBurst();burst.position.y=.36;
  scene.add(halo,burst);
  const shadeMap=feather();
  const shadows=[1,2,3].map(()=>{
    const o=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:shadeMap,transparent:true,depthWrite:false,toneMapped:false}));
    o.rotation.x=-pi/2;scene.add(o);return o
  });
  const shoe=[doll.root.getObjectByName('Shoe0'),doll.root.getObjectByName('Shoe2')];
  const v=new T.Vector3();
  function draw(t,speech=.75,{yaw=0,zoom=1,fx=true,shot=0}={}){
    const last=shot===4,k=t%3;
    const phase=t*.68;
    camera.position.set(0,.36,9.35/zoom); camera.lookAt(0,.47,0);
    act.rotation.y=yaw+(last?.115:-.273)+.15*Math.sin(k*1.6);
    act.position.set(last?-.03:-.011,-.33,0);
    act.scale.setScalar((last?1.04:1.026)*(1+.026*Math.sin(k*2)));
    doll.pose(phase,speech);
    act.updateMatrixWorld(true);
    halo.visible=burst.visible=fx;
    halo.updateTime(t);burst.updateTime(t);
    shadows[0].position.set(.15,-2.64,-.19);shadows[0].scale.set(4.9,2.7,1);shadows[0].material.opacity=.49;
    for(let i=0;i<2;i++){
      const o=shadows[i+1];shoe[i].getWorldPosition(v);
      o.position.set(v.x,-2.61,v.z+.08);o.scale.set(1.76,1.31,1);o.material.opacity=Math.max(.15,1.4-3*(v.y+2.29));
    }
    renderer.render(scene,camera);
  }
  async function portable(){
    const clip=doll.clip();doll.pose(0);
    const binary=await saveGLB(doll.root,[clip]);
    const check=await loadGLB(binary);let meshes=0;
    check.scene.traverse(o=>{if(o.isMesh)meshes++});
    const action=check.animations[0],mixer=new T.AnimationMixer(check.scene);
    mixer.clipAction(action).play();
    const hip=check.scene.getObjectByName('Hip0');
    mixer.setTime(0);const start=hip.quaternion.clone();mixer.setTime(.5);
    if(start.angleTo(hip.quaternion)<.1||meshes<100||action.duration!==2)throw Error('GLB lost rig');
    return {binary,info:{meshes,seconds:action.duration,tracks:action.tracks.length,bytes:binary.byteLength}};
  }
  return {...studio,draw,portable};
}
window.makeReelDNAStage=setup;
