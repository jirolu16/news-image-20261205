// news-image-20261205 entry point (Node 22, standard library only).
//
// draw.py renders the day's front page to entry.png beside this file.
// This program's only job is to put that exact file at
// $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png when the variable
// is unset). It refuses to run when the file is missing, too big, not
// a PNG, or over 1024x1024 pixels. It reads no network and writes
// nothing else, so two runs always produce the same bytes.

import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { closeSync, openSync, readSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// The competition caps the image at one mebibyte.
const BYTE_LIMIT = 1048576;

// The competition also caps the image at 1024 by 1024 pixels.
const PIXEL_LIMIT = 1024;

// The eight bytes every PNG file starts with.
const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);

function abort(reason: string): never {
  console.error("main.ts: " + reason);
  process.exit(1);
}

// A PNG's width and height from its IHDR chunk, or null when the
// first bytes are not a PNG header at all.
function pngDimensions(path: string): { width: number; height: number } | null {
  const fd = openSync(path, "r");
  try {
    const buf = Buffer.alloc(24);
    const got = readSync(fd, buf, 0, buf.length, 0);
    if (got < 24 || !buf.subarray(0, 8).equals(PNG_SIGNATURE)) {
      return null;
    }
    if (buf.toString("ascii", 12, 16) !== "IHDR") {
      return null;
    }
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  } finally {
    closeSync(fd);
  }
}

const folder = dirname(fileURLToPath(import.meta.url));
const from = join(folder, "entry.png");
const destDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const to = join(destDir, "entry.png");

if (!existsSync(from)) {
  abort("entry.png is missing next to main.ts; run python3 draw.py first");
}

const sourceStat = statSync(from);
if (!sourceStat.isFile()) {
  abort("entry.png is not a regular file: " + from);
}
if (sourceStat.size > BYTE_LIMIT) {
  abort(
    "entry.png is " + sourceStat.size + " bytes, over the " +
    BYTE_LIMIT + " byte limit",
  );
}

const dims = pngDimensions(from);
if (dims === null) {
  abort("entry.png is not a PNG with a readable IHDR header: " + from);
}
if (dims.width > PIXEL_LIMIT || dims.height > PIXEL_LIMIT) {
  abort(
    "entry.png is " + dims.width + "x" + dims.height + " pixels, over the " +
    PIXEL_LIMIT + "x" + PIXEL_LIMIT + " pixel limit",
  );
}

mkdirSync(destDir, { recursive: true });
copyFileSync(from, to);

const destStat = statSync(to);
if (destStat.size !== sourceStat.size) {
  abort(
    "copy is incomplete: wrote " + destStat.size + " of " +
    sourceStat.size + " bytes",
  );
}
console.log("copied " + from + " -> " + to + " (" + destStat.size + " bytes)");
