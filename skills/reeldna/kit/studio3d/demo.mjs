import { THREE as T, createStudio, makeHalo, saveGLB, loadGLB } from './engine.mjs';

function assemble() {
  const body = new T.Group();
  body.name = 'Transmitter';
  const enamel = new T.MeshStandardMaterial({ color: 0x14e39a, metalness: 0.28, roughness: 0.3 });
  const dark = new T.MeshStandardMaterial({ color: 0x262033, metalness: 0.34, roughness: 0.4 });
  const paper = new T.MeshStandardMaterial({ color: 0xf2f4f8, metalness: 0.15, roughness: 0.36 });
  const trim = new T.MeshStandardMaterial({ color: 0x8b6cff, metalness: 0.45, roughness: 0.37 });
  const add = (shape, material, z = 0) => {
    const part = new T.Mesh(shape, material);
    part.position.z = z;
    body.add(part);
    return part;
  };
  const bell = [[0, -1], [0.27, -1], [0.29, -0.87], [0.34, -0.47], [0.39, -0.13],
    [0.52, 0.23], [0.72, 0.58], [0.94, 0.84], [0.94, 0.9], [0.88, 0.88],
    [0.67, 0.63], [0.46, 0.24], [0.33, -0.13], [0, -0.15]];
  add(new T.LatheGeometry(bell.map(([x, y]) => new T.Vector2(x, y)), 96), paper).rotation.x = Math.PI / 2;
  add(new T.TorusGeometry(0.93, 0.073, 16, 96), enamel, 0.88);
  add(new T.TorusGeometry(0.394, 0.036, 16, 64), trim, -0.08);
  add(new T.CylinderGeometry(0.36, 0.34, 0.79, 64), dark, -0.59).rotation.x = Math.PI / 2;
  add(new T.TorusGeometry(0.33, 0.033, 12, 64), enamel, -0.89);
  add(new T.CapsuleGeometry(0.18, 0.45, 10, 48), trim, 0.16).rotation.x = Math.PI / 2;
  const handle = add(new T.CapsuleGeometry(0.17, 0.8, 8, 36), dark, -0.52);
  handle.position.y = -0.74;
  handle.rotation.x = -0.28;
  const times = [0, 0.7, 1.8, 3];
  const rotations = [-1.25, -0.43, 0.8, -1.25].flatMap((y, i) =>
    new T.Quaternion().setFromEuler(new T.Euler(-0.23, y, [0.08, -0.26, 0.21, 0.08][i])).toArray());
  const turn = new T.QuaternionKeyframeTrack(body.name + '.quaternion', times, rotations);
  const lift = new T.VectorKeyframeTrack(body.name + '.position', times,
    [0, -0.03, 0, 0, 0.13, 0, 0, 0.02, 0, 0, -0.03, 0]);
  return { body, take: new T.AnimationClip('Call', 3, [turn, lift]) };
}

export async function demo(canvas, backend) {
  const studio = await createStudio(canvas, { backend });
  const { renderer } = studio;
  const scene = new T.Scene();
  scene.background = new T.Color(0x0b0d12);
  const camera = new T.PerspectiveCamera(37, canvas.width / canvas.height, 0.05, 40);
  camera.position.z = 5.8;
  const { body, take } = assemble();
  const binary = await saveGLB(body, [take]);
  const file = await loadGLB(binary);
  const clip = file.animations[0];
  const mixer = new T.AnimationMixer(file.scene);
  mixer.clipAction(clip).play();
  const halo = makeHalo({ opacity: 0.84 });
  halo.scale.setScalar(2.35);
  halo.position.z = -1.35;
  const key = new T.DirectionalLight(0xffeee3, 2.2);
  key.position.set(2, 4, 2);
  const edge = new T.DirectionalLight(0x9e8bff, 4);
  edge.position.set(-2, 2, -2);
  scene.add(file.scene, key, edge, halo, new T.HemisphereLight(0xe6ffff, 0x685373, 1.3));
  const draw = seconds => {
    mixer.setTime(seconds);
    halo.updateTime(seconds);
    renderer.render(scene, camera);
  };
  draw(0);
  return { ...studio, binary, file, draw };
}

if (document.querySelector('#studio-demo')) {
  const canvas = document.querySelector('#studio-demo');
  const status = document.querySelector('#status');
  const requested = new URLSearchParams(location.search).get('backend') || 'auto';
  window.demoReady = demo(canvas, requested).then(result => {
    status.textContent = result.backend === 'webgpu' ? 'WebGPU' : 'WebGL 2';
    let time = 0;
    let started = performance.now();
    const scrub = document.querySelector('#scrub');
    const play = document.querySelector('#play');
    const download = document.querySelector('#download');
    function tick(now) {
      time = ((now - started) / 1000) % 3;
      scrub.value = time;
      result.draw(time);
    }
    function running(enabled) {
      started = performance.now() - time * 1000;
      play.textContent = enabled ? 'Pause' : 'Play';
      play.setAttribute('aria-pressed', String(enabled));
      result.renderer.setAnimationLoop(enabled ? tick : null);
    }
    play.onclick = () => running(play.getAttribute('aria-pressed') !== 'true');
    scrub.oninput = () => {
      running(false);
      time = Number(scrub.value);
      result.draw(time);
    };
    download.onclick = () => {
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([result.binary], { type: 'model/gltf-binary' }));
      link.download = 'transmitter.glb';
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    };
    play.disabled = scrub.disabled = download.disabled = false;
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) running(true);
    return result;
  }).catch(error => {
    status.textContent = error.message;
    throw error;
  });
}
