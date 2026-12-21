// Can run as an ES module in Node, or as a bundle produced by ../build.mjs.
import { makeBurst } from './burst.mjs';
import preset from './preset.json' with { type: 'json' };

function check(condition, detail) {
  if (!condition) throw new Error(detail);
}

check(preset.particles.length === preset.count, 'Incorrect preset size');
for (const row of preset.particles) {
  const [a, speed, delay, size, spin, drift, color] = row;
  check(row.length === 7 && row.every(Number.isFinite), 'Expected seven numbers');
  check(a >= 0 && a <= Math.PI * 2 && speed > 0, 'Invalid emission');
  check(delay >= .08 && delay < .5 && size > 0, 'Invalid timing or scale');
  check(spin !== 0 && Math.abs(drift) < .5, 'Invalid angular velocity');
  check(Number.isInteger(color) && color >= 0 && color < 4, 'Invalid palette index');
}

const burst = makeBurst();
function sample(t) {
  const frame = [];
  burst.updateTime(t);
  for (const mesh of burst.children) {
    check(mesh.isInstancedMesh && mesh.visible === (mesh.count > 0), 'Incorrect batch state');
    const values = mesh.instanceMatrix.array;
    for (let i = 0; i < mesh.count; ++i) {
      const matrix = Array.from(values.subarray(i * 16, (i + 1) * 16));
      check(matrix.every(Number.isFinite), 'Invalid instance matrix');
      check(matrix[14] < -.7 && matrix[14] > -1.3, 'Unexpected depth');
      frame.push(matrix);
    }
  }
  return frame;
}
check(sample(0).length === 0 && sample(.08).length === 0, 'Unexpected pre-roll');
const reference = sample(.75);
check(reference.length === preset.count, 'Expected all particles at 750 ms');
check(JSON.stringify(sample(1.5)) !== JSON.stringify(reference), 'Animation is frozen');
check(JSON.stringify(sample(3.75)) === JSON.stringify(reference), 'Time loop changed');
check(sample(15).length === 0, 'Last frame should clear the stage');
check(JSON.stringify(sample(.75)) === JSON.stringify(reference), 'Seek is not deterministic');
burst.dispose();
check(!burst.children.length, 'Expected an empty group on disposal');
console.log('Particle timing, data, geometry, loop, seek and cleanup checks passed.');
