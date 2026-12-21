// Bundle locally. No render loop: seeking must also work backwards.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const canvas = document.getElementById('fit');
const renderer = new T.WebGLRenderer({canvas, alpha:true, antialias:true, preserveDrawingBuffer:true});
renderer.setSize(820,760,false);
const world = new T.Scene();
const camera = new T.OrthographicCamera(-3.25,3.25,3.012,-3.012,0.1,50);
camera.position.set(4,9,6);
camera.lookAt(0,0.75,0);
const assembly = new T.Group();
world.add(assembly);
world.add(new T.HemisphereLight(0xe1efff,0x556388,1.7));
for(const [x,y,z,intensity] of [[-5,6,2,2.6],[5,3,-4,1.8],[1,2,7,.5]]) {
  const lamp=new T.DirectionalLight(0xffffff,intensity);
  lamp.position.set(x,y,z);
  world.add(lamp);
}
const gltf=new GLTFLoader();
const part=(name,color)=>new Promise((resolve,reject)=>{
  const buf=Uint8Array.from(atob(window.fitParts[name]),x=>x.charCodeAt(0));
  gltf.parse(buf.buffer,'',model=>{
    const object=model.scene;
    object.traverse(node=>{
      if(node.isMesh)node.material=new T.MeshStandardMaterial({color,metalness:.18,roughness:.32,flatShading:true});
    });
    assembly.add(object);
    resolve(object);
  },reject);
});
const ready=Promise.all([part('plate',0x526695),part('key',0x0fd690)]).then(([plate,key])=>{
  const cap=new T.Mesh(new T.RingGeometry(.35,.39,48),new T.MeshBasicMaterial({color:0x064b3e}));
  cap.rotation.x=-Math.PI/2;
  cap.position.y=.46;
  key.add(cap);
  const ease=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)};
  window.fitAt=t=>{
    const turn=ease((t-.14)/.96), drop=ease((t-1.16)/.71);
    key.rotation.y=(1-turn)*Math.PI*.5;
    key.position.y=2.35-2.28*drop;
    assembly.rotation.y=-.52+.75*ease(t/3);
    assembly.position.y=.42*drop;
    cap.material.color.set(t>=1.87?0xffffff:0x064b3e);
    renderer.render(world,camera);
  };
  window.fitAt(0);
  window.benchmarkFit=(count,batched)=>{
    const geo=new T.CylinderGeometry(.18,.18,.24,6);
    const mat=new T.MeshBasicMaterial({color:0x15de94});
    const group=new T.Scene(), obj=new T.Object3D();
    const inst=batched?new T.InstancedMesh(geo,mat,count):null;
    const w=Math.ceil(Math.sqrt(count));
    for(let i=0;i<count;i++){
      obj.position.set((i%w-w/2+.5)*4/w,0,(Math.floor(i/w)-w/2+.5)*4/w);
      obj.scale.setScalar(8/w);obj.updateMatrix();
      if(batched)inst.setMatrixAt(i,obj.matrix);
      else {const item=new T.Mesh(geo,mat);item.applyMatrix4(obj.matrix);group.add(item)}
    }
    if(inst)group.add(inst);
    renderer.render(group,camera);
    renderer.getContext().finish();
    const start=performance.now();
    for(let i=0;i<6;i++)renderer.render(group,camera);
    renderer.getContext().finish();
    const row={count,batched,ms:(performance.now()-start)/6,calls:renderer.info.render.calls,
      triangles:renderer.info.render.triangles,matrixBytes:count*16*4};
    inst?.dispose();geo.dispose();mat.dispose();
    return row;
  };
});
window.fitReady=ready;
window.__hf=window.__hf||{};
window.__hf.buildReady=window.__hf.buildReady||{};
window.__hf.buildReady.fit=ready;
