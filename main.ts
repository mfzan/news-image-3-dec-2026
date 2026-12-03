// news-image-20261203 entrypoint (Node 22, standard library only).
//
// The front page is drawn ahead of time by build_image.py (pure Pillow, no
// network, no clock: the same bytes every run) and committed as entry.png.
// This program only places that file where the grader looks for it.
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The gate wants a whole PNG or JPEG of at most 1 MiB and 1024x1024 px at
// /output/entry.png, world-readable. A copy of a fixed file is trivially
// deterministic: two runs write the same bytes.

import { chmodSync, copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const SOURCE = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const TARGET = join(OUT_DIR, "entry.png");

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const JPEG_MAGIC = Buffer.from([0xff, 0xd8, 0xff]);

const head = readFileSync(SOURCE).subarray(0, 8);
const isPng = head.equals(PNG_MAGIC);
const isJpeg = head.subarray(0, 3).equals(JPEG_MAGIC);
if (!isPng && !isJpeg) {
  throw new Error("entry.png is neither a PNG nor a JPEG (bad first bytes)");
}
const bytes = statSync(SOURCE).size;
if (bytes > 1048576) {
  throw new Error(`entry.png is ${bytes} bytes, over the 1 MiB gate`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SOURCE, TARGET);
chmodSync(TARGET, 0o644);
if (!existsSync(TARGET) || statSync(TARGET).size !== bytes) {
  throw new Error("copy to /output/entry.png did not land intact");
}
console.log(`wrote ${TARGET} (${bytes} bytes, ${isPng ? "PNG" : "JPEG"})`);
