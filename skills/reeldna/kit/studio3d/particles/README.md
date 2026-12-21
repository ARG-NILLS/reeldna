# Megaphone confetti

The browser loads [preset.json](preset.json) with 220 particles from seed 5547. The optional [C++17 generator](preset.cpp) prepares the numbers offline. Three.js groups round and ribbon pieces in two instanced meshes with a shared glossy material.

## Use in a scene

Import the layer from your stage and render with the [parent studio](../engine.mjs). It expects a Y-up camera at z = 7, a portrait 9:16 frame and a lit scene. Position the group in x and y to move the source. The pieces already sit near z = −1. Leave this procedural effect outside the exported GLB.

```js
import { makeBurst } from './particles/burst.mjs';

const burst = makeBurst();
scene.add(burst);
function draw(frame) {
  burst.updateTime(frame / 30);
  renderer.render(scene, camera);
}
function teardown() {
  scene.remove(burst);
  burst.dispose();
}
```

The clock restarts every three seconds. Pieces begin at 80 ms, expand with drag, curl, fall and shrink before the next beat. The current absolute time controls every transform. Scrubbing works in either direction.

## Regenerate a preset

From this directory, choose a fresh build folder. The program accepts a decimal unsigned 32-bit seed, count from 1 through 10000 and an optional output path. It writes JSON to standard output if the path is omitted. An existing output file will be overwritten.

**macOS or Linux**

```sh
mkdir -p build
c++ -std=c++17 -O2 -Wall -Wextra preset.cpp -o build/preset
build/preset 5547 220 build/candidate.json
python3 test_preset.py build/preset
```

**Windows Developer PowerShell for Visual Studio**

```powershell
New-Item -ItemType Directory -Force build
cl /std:c++17 /O2 /EHsc /W4 /Fobuild\preset.obj /Febuild\preset.exe preset.cpp
.\build\preset.exe 5547 220 build\candidate.json
python test_preset.py build\preset.exe
```

For a custom shot, change the two numbers, inspect the candidate, then replace `preset.json` and rebuild the browser bundle. Preserve LF lines. Keep native binaries and generated test files out of source control. Each row contains angle in radians, radial distance scale, delay in seconds, size in world units, spin in radians per second, angular drift in radians per second and palette index. The palette lives in [burst.mjs](burst.mjs).

## Check the animation

Use Node 22.12+ with Three.js installed in this directory or an ancestor. The studio bundler can also resolve dependencies from a separate directory.

```sh
node test.mjs
# Or use the same dependency folder as the studio
node ../build.mjs test.mjs build/check.js /path/to/node_modules
node build/check.js
```

The JS check exercises the sampled data, depth range, clock, loop boundary, reverse seeking and cleanup. A renderer may rasterize a few edges differently across GPU drivers.
