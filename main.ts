// main.ts — news-image-20261126, "The World in One Day", Thu 26 Nov 2026.
//
// The entry is the atlas page drawn by draw.py and committed beside this
// file as entry.png. This program is the graded entrypoint: it checks the
// shipped PNG against the competition's file rules (real PNG bytes, at
// most 1 MiB, at most 1024x1024, ends with the IEND chunk) and then copies
// it, byte for byte, to the output directory as entry.png. It runs
// offline with the Node standard library only, and every run writes
// exactly the same bytes.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const LIMIT_BYTES = 1_048_576; // 1 MiB
const LIMIT_DIM = 1024;
const SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const IEND_TAIL = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);

function die(message: string): never {
  console.error(`entry check failed: ${message}`);
  process.exit(1);
}

function digest(buf: Buffer): string {
  return createHash("sha256").update(buf).digest("hex");
}

function main(): void {
  const root = dirname(fileURLToPath(import.meta.url));
  const png = readFileSync(join(root, "entry.png"));

  if (png.length > LIMIT_BYTES) die(`entry.png is ${png.length} bytes, over the 1 MiB limit`);
  if (png.length < SIGNATURE.length || !png.subarray(0, 8).equals(SIGNATURE)) {
    die("entry.png does not start with the PNG signature");
  }
  if (!png.subarray(png.length - IEND_TAIL.length).equals(IEND_TAIL)) {
    die("entry.png does not end with the IEND chunk");
  }
  // IHDR sits right after the signature: length(4) + "IHDR"(4) + w(4) + h(4).
  const width = png.readUInt32BE(16);
  const height = png.readUInt32BE(20);
  if (width > LIMIT_DIM || height > LIMIT_DIM) {
    die(`entry.png is ${width}x${height}, over the 1024x1024 limit`);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  writeFileSync(target, png);
  console.log(`wrote ${target}: ${png.length} bytes, ${width}x${height}, sha256 ${digest(png)}`);
}

main();
