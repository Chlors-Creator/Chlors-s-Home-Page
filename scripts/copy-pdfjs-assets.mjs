import { cp, mkdir, rm } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const pdfjsEntry = fileURLToPath(import.meta.resolve('pdfjs-dist'));
const packageDirectory = resolve(dirname(pdfjsEntry), '..');
const outputDirectory = resolve('public/pdfjs');
const assetDirectories = ['cmaps', 'standard_fonts', 'wasm'];

await mkdir(outputDirectory, { recursive: true });

for (const directory of assetDirectories) {
  const source = resolve(packageDirectory, directory);
  const destination = resolve(outputDirectory, directory);
  await rm(destination, { recursive: true, force: true });
  await cp(source, destination, { recursive: true });
}

