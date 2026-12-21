import * as THREE from 'three/webgpu';
import preset from './preset.json' with { type: 'json' };

const palette = [0x10C685, 0x8462FA, 0xFFCD67, 0x4087FD].map(hex => new THREE.Color(hex));
const ease = x => x * x * (3 - 2 * x);

/**
 * Seekable, absolute-time particles for an upright 9:16 stage.
 * Keep this procedural layer separate from GLB exports.
 */
export function makeBurst() {
  const group = new THREE.Group();
  group.name = 'Megaphone confetti';
  const material = new THREE.MeshStandardMaterial({ metalness: 0.14, roughness: 0.3 });
  const spark = new THREE.Object3D();
  const batch = (geometry, round) => {
    const rows = preset.particles.filter((_, index) => (index % 3 === 0) === round);
    const mesh = new THREE.InstancedMesh(geometry, material, rows.length);
    mesh.name = round ? 'Coins' : 'Ribbons';
    mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    // Each frame packs the visible instances at the start of the buffers.
    mesh.setColorAt(0, palette[0]);
    mesh.instanceColor.setUsage(THREE.DynamicDrawUsage);
    mesh.frustumCulled = false;
    group.add(mesh);
    return {mesh, rows};
  };
  const batches = [];
  if (preset.count > 1) batches.push(batch(new THREE.BoxGeometry(1, 0.33, 0.08), false));
  batches.push(batch(new THREE.CylinderGeometry(.38, .38, .09, 12).rotateX(Math.PI / 2), true));

  group.updateTime = seconds => {
    if (!Number.isFinite(seconds)) throw new TypeError('Expected an absolute time in seconds');
    const shot = Math.floor(seconds / 3);
    const local = seconds - shot * 3;
    const windDown = ease(Math.min(1, (3 - local) / 0.76));
    for (const {mesh, rows} of batches) {
      let visible = 0;
      for (const [angle, speed, delay, size, spin, drift, color] of rows) {
        const age = local - delay;
        if (age <= 0) continue;
        // The plume decelerates under drag and curls away from the centre.
        const radius = speed * (1 - Math.exp(-2.5 * age));
        const theta = angle + 0.86 * (1 - Math.exp(-1.85 * age)) + drift * age;
        const flutter = age * spin + angle;
        const scale = size * ease(Math.min(age / .09, 1)) * windDown;
        if (scale < .001) continue;
        spark.position.set(
          radius * Math.cos(theta) + .07 * Math.sin(flutter),
          1.48 * radius * Math.sin(theta) + .47 * age - .345 * age * age,
          -1 + .2 * Math.sin(angle * 3 + age) + .09 * drift
        );
        spark.rotation.set(.87 * Math.sin(flutter), flutter * .73, theta + .8 * flutter);
        spark.scale.setScalar(scale);
        spark.updateMatrix();
        mesh.setMatrixAt(visible, spark.matrix);
        mesh.setColorAt(visible++, palette[color]);
      }
      mesh.count = visible;
      mesh.visible = visible > 0;
      mesh.instanceMatrix.needsUpdate = true;
      mesh.instanceColor.needsUpdate = true;
    }
    return group;
  };

  group.dispose = () => {
    for (const {mesh} of batches) {
      mesh.dispose();
      mesh.geometry.dispose();
    }
    material.dispose();
    group.clear();
  };
  return group.updateTime(0);
}
