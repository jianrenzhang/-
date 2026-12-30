import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const frameDir = path.join(root, "output", "video", "frames");
const videoDir = path.join(root, "output", "video");
fs.mkdirSync(videoDir, { recursive: true });

const slides = JSON.parse(fs.readFileSync(path.join(root, "tuwen.json"), "utf8"));
const files = [
  "00-cover.png",
  ...slides.map((slide) => `${slide.id}.png`),
  "99-end.png",
];

const listPath = path.join(videoDir, "concat.txt");
const lines = [];
for (const file of files) {
  const duration = file.startsWith("00-")
    ? 2.4
    : file.startsWith("99-")
      ? 2.4
      : 1.9;
  const full = path.join(frameDir, file).replaceAll("\\", "/");
  lines.push(`file '${full}'`);
  lines.push(`duration ${duration}`);
}
const last = path.join(frameDir, files[files.length - 1]).replaceAll("\\", "/");
lines.push(`file '${last}'`);
fs.writeFileSync(listPath, lines.join("\n"), "utf8");

const outPath = path.join(videoDir, "programmer-prompt-douyin.mp4");
const args = [
  "-y",
  "-f", "concat",
  "-safe", "0",
  "-i", listPath,
  "-f", "lavfi",
  "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
  "-vf", "fps=30,format=yuv420p",
  "-c:v", "libx264",
  "-preset", "medium",
  "-crf", "18",
  "-c:a", "aac",
  "-shortest",
  "-movflags", "+faststart",
  outPath,
];

const result = spawnSync("ffmpeg", args, { stdio: "inherit" });
if (result.status !== 0) {
  process.exit(result.status ?? 1);
}
console.log("wrote", outPath);
