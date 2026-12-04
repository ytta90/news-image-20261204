// The World Today — news-image-20261204 entry (Node 22, standard library only).
// The program copies the front page beside this file to /output/entry.png.
// The picture itself was drawn fresh for Friday 4 December 2026 by render.py
// in this repository (Pillow, no network, deterministic); this file only
// carries it to the output directory, and names on stderr any gate limit
// the picture is past, so a local run shows it before you submit.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from 'node:fs';
import { closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const src = new URL('./entry.png', import.meta.url);
const dest = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');
copyFileSync(src, dest);

for (const line of pictureRefusals(src, { maxBytes: 1048576, maxWidth: 1024, maxHeight: 1024 })) {
  console.error(line);
}

/** One line per gate limit the picture at `file` is past; none when it is within them. */
function pictureRefusals(file: URL, limits: { maxBytes: number; maxWidth: number; maxHeight: number }): string[] {
  const fd = openSync(file, 'r');
  let bytes: number;
  let head: Buffer;
  try {
    bytes = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(bytes, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const name = file.pathname.slice(file.pathname.lastIndexOf('/') + 1);
  const size = pngSize(head);
  const found: string[] = [];
  if (bytes > limits.maxBytes) found.push(`picture cap: ${name} is ${bytes.toLocaleString('en-US')} bytes (max ${limits.maxBytes.toLocaleString('en-US')})`);
  if (size === null) found.push(`picture: ${name} is not a PNG whose size can be read`);
  else if (size.width > limits.maxWidth || size.height > limits.maxHeight) {
    found.push(`picture cap: ${name} is ${size.width}x${size.height} pixels (max ${limits.maxWidth}x${limits.maxHeight})`);
  }
  if (found.length === 0) return [];
  const facts = size === null ? `${bytes.toLocaleString('en-US')} bytes` : `${bytes.toLocaleString('en-US')} bytes, ${size.width}x${size.height} pixels`;
  return [`main.ts: copied ${name} (${facts}), but the gate refuses it:`, ...found.map((line) => `  ${line}`)];
}

/** A PNG's width and height from its IHDR chunk, or null when it is not a PNG. */
function pngSize(b: Uint8Array): { width: number; height: number } | null {
  const png = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  if (b.length >= 24 && png.every((v, i) => b[i] === v) && String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') {
    return { width: u32(16), height: u32(20) };
  }
  return null;
}
