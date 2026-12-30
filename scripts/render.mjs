import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const prompts = JSON.parse(fs.readFileSync(path.join(root, "scenes.json"), "utf8"));
const template = fs.readFileSync(path.join(root, "template.html"), "utf8");

const jobs = [
  { dir: path.join(root, "output", "images"), width: 1080, height: 1920 },
  { dir: path.join(root, "output", "notes"), width: 1080, height: 1440 },
];

const browser = await chromium.launch({ channel: "msedge", headless: true });

for (const job of jobs) {
  fs.mkdirSync(job.dir, { recursive: true });
  const page = await browser.newPage({
    viewport: { width: job.width, height: job.height },
    deviceScaleFactor: 1,
  });
  const frames = [
    { kind: "cover", file: "00-cover.png" },
    ...prompts.map((text, index) => ({
      kind: "bubble",
      text,
      file: `${String(index + 1).padStart(2, "0")}.png`,
    })),
    { kind: "end", file: "99-end.png" },
  ];

  for (const frame of frames) {
    const payload = { ...frame, width: job.width, height: job.height };
    const html = template.replace(
      "<script>",
      `<script>window.__SCENE__ = ${JSON.stringify(payload)};</script><script>`
    );
    const htmlPath = path.join(job.dir, `${frame.file}.html`);
    fs.writeFileSync(htmlPath, html, "utf8");
    await page.goto(`file://${htmlPath.replaceAll("\\", "/")}`);
    await page.waitForTimeout(60);
    await page.screenshot({ path: path.join(job.dir, frame.file), type: "png" });
    fs.unlinkSync(htmlPath);
    console.log(job.width, "x", job.height, frame.file);
  }
  await page.close();
}

await browser.close();
