import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const slides = JSON.parse(fs.readFileSync(path.join(root, "tuwen.json"), "utf8"));
const template = fs.readFileSync(path.join(root, "video.html"), "utf8");
const outDir = path.join(root, "output", "video", "frames");
fs.mkdirSync(outDir, { recursive: true });

const frames = [
  { kind: "cover", file: "00-cover.png" },
  ...slides.map((slide) => ({ ...slide, kind: "bubble", file: `${slide.id}.png` })),
  { kind: "end", file: "99-end.png" },
];

const browser = await chromium.launch({ channel: "msedge", headless: true });
const page = await browser.newPage({
  viewport: { width: 1080, height: 1920 },
  deviceScaleFactor: 1,
});

for (const frame of frames) {
  const html = template.replace(
    "<script>",
    `<script>window.__SCENE__ = ${JSON.stringify(frame)};</script><script>`
  );
  const htmlPath = path.join(outDir, `${frame.file}.html`);
  fs.writeFileSync(htmlPath, html, "utf8");
  await page.goto(`file://${htmlPath.replaceAll("\\", "/")}`);
  await page.waitForTimeout(80);
  await page.screenshot({
    path: path.join(outDir, frame.file),
    type: "png",
  });
  fs.unlinkSync(htmlPath);
  console.log("rendered", frame.file);
}

await browser.close();
