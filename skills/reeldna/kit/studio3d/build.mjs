// Bundle the chosen browser entry with the exact same Three.js instance in every addon.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';

export async function bundle(entry, output, nodeModules = 'node_modules') {
  const modules = resolve(nodeModules);
  const local = createRequire(join(modules, 'build.cjs'));
  const esbuild = local('esbuild');
  const three = local.resolve('three/webgpu');
  await esbuild.build({
    entryPoints: [resolve(entry)],
    bundle: true,
    platform: 'browser',
    format: 'iife',
    target: 'es2022',
    outfile: resolve(output),
    nodePaths: [modules],
    minify: true,
    banner: { js: '/*!\n' + readFileSync(resolve(three, '../../LICENSE'), 'utf8') + '\n*/' },
    plugins: [{
      name: 'three-webgpu',
      setup(build) {
        build.onResolve({ filter: /^three(\/webgpu)?$/ }, () => ({ path: three }));
        build.onResolve({ filter: /^three\/(tsl|addons\/.*)$/ }, ({ path }) => ({ path: local.resolve(path) }));
      },
    }],
  });
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  const [, , src, dest, modules] = process.argv;
  if (!src || !dest) throw new Error('Usage: node build.mjs entry.mjs out.js [node_modules]');
  await bundle(src, dest, modules);
}
