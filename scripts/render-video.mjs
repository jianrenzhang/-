import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const slides = JSON.parse(fs.readFileSync(path.join(root, "tuwen.json"), "utf8"));
const cropDir = path.join(root, "output", "tuwen");
const outDir = path.join(root, "output", "video", "frames");
fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });

const FRAME_W = 1080;
const FRAME_H = 1920;
const MAX_CROP_W = 1000;
const BG = "0x111111";

function pngSize(file) {
  const buf = fs.readFileSync(file);
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function even(n) {
  const rounded = Math.max(2, Math.round(n));
  return rounded % 2 === 0 ? rounded : rounded - 1;
}

const crops = slides.map((slide) => {
  const file = path.join(cropDir, `${slide.id}.png`);
  if (!fs.existsSync(file)) {
    throw new Error(`missing crop ${file}`);
  }
  return { slide, file, ...pngSize(file) };
});

const widest = Math.max(...crops.map((crop) => crop.width));
const scale = MAX_CROP_W / widest;

for (const crop of crops) {
  const file = crop.file;
  const slide = crop.slide;
  const width = Math.min(MAX_CROP_W, even(crop.width * scale));
  const height = even(crop.height * scale);
  const out = path.join(outDir, `${slide.id}.png`);
  const vf = `scale=${width}:${height}:flags=lanczos,pad=${FRAME_W}:${FRAME_H}:(ow-iw)/2:(oh-ih)/2:color=${BG}`;
  const result = spawnSync(
    "ffmpeg",
    ["-y", "-i", file, "-vf", vf, "-frames:v", "1", "-update", "1", out],
    { stdio: "inherit" }
  );
  if (result.status !== 0) {
    process.exit(result.status ?? 1);
  }
  console.log("rendered", `${slide.id}.png`, `${width}x${height}`, `frame ${FRAME_W}x${FRAME_H}`);
}
