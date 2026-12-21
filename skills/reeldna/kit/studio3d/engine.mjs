// Browser-only helpers. Always await initialization and record the *actual* backend.
import * as THREE from 'three/webgpu';
import { color as rgb, cos, float, mix, sin, smoothstep, uniform, uv } from 'three/tsl';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export { THREE };

export async function createStudio(canvas, { backend = 'auto' } = {}) {
  if (!['auto', 'webgpu', 'webgl2'].includes(backend)) throw new RangeError('Unknown graphics backend');
  if (!canvas?.width || !canvas?.height) throw new TypeError('Pass a sized canvas');
  const renderer = new THREE.WebGPURenderer({
    canvas, forceWebGL: backend === 'webgl2', antialias: true, alpha: true,
  });
  await renderer.init();
  const active = renderer.backend.isWebGPUBackend ? 'webgpu'
    : renderer.backend.isWebGLBackend ? 'webgl2' : undefined;
  if (!active || (backend !== 'auto' && active !== backend)) {
    renderer.dispose();
    throw new Error('Requested ' + backend + ' but Three.js initialized ' + (active || 'unknown'));
  }
  renderer.setPixelRatio(1);
  renderer.setSize(canvas.width, canvas.height, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.12;
  return { renderer, backend: active };
}

// Keep procedural nodes in the stage, outside the portable model.
export async function saveGLB(group, clips = group.animations || []) {
  group.updateMatrixWorld(true);
  return new GLTFExporter().parseAsync(group, {
    binary: true, animations: clips, trs: true, onlyVisible: false,
  });
}

export async function loadGLB(bytes) {
  if (!(bytes instanceof ArrayBuffer) || bytes.byteLength < 20 ||
      new DataView(bytes).getUint32(0, true) !== 0x46546c67) {
    throw new TypeError('Expected a binary glTF ArrayBuffer');
  }
  // Accept self-contained GLBs. A browser preview should never fetch sidecar files.
  const manager = new THREE.LoadingManager();
  manager.setURLModifier(url => {
    if (/^(blob:|data:)/.test(url)) return url;
    throw new Error('Embed all buffers and textures in the GLB');
  });
  return new GLTFLoader(manager).parseAsync(bytes, '');
}

// A pair of thin, softly lit sound waves. Time is supplied by the editor's frame clock.
export function makeHalo({ color = 0x14e39a, accent = 0x8b6cff, opacity = 0.6 } = {}) {
  const clock = uniform(0);
  const p = uv().sub(0.5).mul(2);
  const r = p.length();
  const phase = p.y.mul(2.2).add(p.x.mul(1.3)).add(clock.mul(1.8));
  const mid = sin(phase).mul(0.035).add(0.78);
  const distance = r.sub(mid).abs();
  const rim = smoothstep(0.008, 0.021, distance).oneMinus();
  const bloom = smoothstep(0.01, 0.17, distance).oneMinus().pow(2).mul(0.33);
  const echo = smoothstep(0.002, 0.009, r.sub(mid).sub(0.095).abs()).oneMinus().mul(0.54);
  const blend = cos(phase).mul(0.5).add(0.5);
  const mat = new THREE.MeshBasicNodeMaterial({ transparent: true, depthWrite: false });
  mat.colorNode = mix(rgb(color), rgb(accent), blend).mul(float(1.35));
  mat.opacityNode = rim.add(bloom).add(echo).clamp(0, 1).mul(opacity);
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
  mesh.name = 'StudioHalo';
  mesh.updateTime = seconds => { clock.value = seconds; };
  return mesh;
}
