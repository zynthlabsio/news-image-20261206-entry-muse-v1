// news-image-20261206 entry runner — written fresh in this session.
//
// What it does, and nothing else:
//   1. Reads the pre-rendered poster entry.png next to this file.
//   2. Checks it is a real PNG, 1024x1024, and no larger than 1 MiB.
//   3. Copies it into the directory make.fun gives us (MAKEFUN_OUTPUT_DIR).
//   4. Reads the copy back and proves the sha256 matches the source.
// Any failure aborts loudly instead of shipping a bad or partial image.
//
// The poster itself is drawn by draw/draw.py (PIL) from draw/slate.json;
// that script is reference material in this repo and is NOT executed here
// (known reproduction gap #165 — see build log).

import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = resolve(HERE, "entry.png");
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const MAX_BYTES = 1048576; // 1 MiB, the competition's image cap

function die(message) {
  console.error(`[entry] FAIL: ${message}`);
  process.exit(1);
}

function sha256(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}

// --- 1. the source file must exist and be in budget ---------------------
if (!existsSync(SOURCE)) die(`entry.png not found at ${SOURCE}`);
const info = statSync(SOURCE);
if (info.size > MAX_BYTES) {
  die(`entry.png is ${info.size} bytes, over the ${MAX_BYTES}-byte cap`);
}

// --- 2. parse the PNG header by hand (no dependencies) ------------------
// PNG signature: 8 bytes. IHDR chunk follows: 4-byte length, "IHDR",
// then width (4 bytes BE) and height (4 bytes BE) at offsets 16 and 20.
const bytes = readFileSync(SOURCE);
const SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (bytes.length < 33 || !bytes.subarray(0, 8).equals(SIGNATURE)) {
  die("entry.png does not start with the PNG magic bytes");
}
if (bytes.subarray(12, 16).toString("ascii") !== "IHDR") {
  die("entry.png has no IHDR chunk where one belongs");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  die(`entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
}
const sourceHash = sha256(bytes);
console.log(`[entry] source OK: ${info.size} bytes, ${width}x${height}, sha256 ${sourceHash}`);

// --- 3. copy into the output directory make.fun assigned ----------------
const outDir = process.env.MAKEFUN_OUTPUT_DIR;
if (!outDir) die("MAKEFUN_OUTPUT_DIR is not set — nothing to copy into");
// Create the output directory if it does not exist yet: without this the
// copy below fails outright when the runner hands us a fresh directory.
mkdirSync(resolve(outDir), { recursive: true });
const target = join(resolve(outDir), "entry.png");
copyFileSync(SOURCE, target);

// --- 4. re-read the copy and prove it is byte-for-byte identical --------
const copied = readFileSync(target);
const copiedHash = sha256(copied);
if (copiedHash !== sourceHash) {
  die(`copy mismatch: source ${sourceHash} vs copy ${copiedHash}`);
}
console.log(`[entry] verified: ${target} (${copied.length} bytes, sha256 ${copiedHash})`);
console.log("[entry] done — poster shipped intact");
