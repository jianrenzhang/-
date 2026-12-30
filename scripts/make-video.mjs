import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const imageDir = path.join(root, "output", "images");
const videoDir = path.join(root, "output", "video");
fs.mkdirSync(videoDir, { recursive: true });

const scenes = JSON.parse(fs.readFileSync(path.join(root, "scenes.json"), "utf8"));
const turnCount = Object.fromEntries(scenes.map((scene) => [scene.id, scene.turns.length]));

const files = fs
  .readdirSync(imageDir)
  .filter((name) => name.endsWith(".png"))
  .sort((a, b) => a.localeCompare(b, "en"));

const listPath = path.join(videoDir, "concat.txt");
const lines = [];
for (const file of files) {
  const id = file.replace(".png", "");
  const duration = file.startsWith("00-")
    ? 2.4
    : file.startsWith("99-")
      ? 3.0
      : turnCount[id] >= 4
        ? 2.8
        : 2.2;
  const full = path.join(imageDir, file).replaceAll("\\", "/");
  lines.push(`file '${full}'`);
  lines.push(`duration ${duration}`);
}
const last = path.join(imageDir, files[files.length - 1]).replaceAll("\\", "/");
lines.push(`file '${last}'`);
fs.writeFileSync(listPath, lines.join("\n"), "utf8");

const outPath = path.join(videoDir, "programmer-ai-douyin.mp4");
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
