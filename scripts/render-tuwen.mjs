import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const slides = JSON.parse(fs.readFileSync(path.join(root, "tuwen.json"), "utf8"));
const template = fs.readFileSync(path.join(root, "tuwen.html"), "utf8");
const outDir = path.join(root, "output", "tuwen");
fs.rmSync(outDir, { recursive: true, force: true });
fs.mkdirSync(outDir, { recursive: true });

const browser = await chromium.launch({ channel: "msedge", headless: true });
const page = await browser.newPage({
  viewport: { width: 1800, height: 800 },
  deviceScaleFactor: 2,
});

for (const slide of slides) {
  const html = template.replace(
    "<script>",
    `<script>window.__SLIDE__ = ${JSON.stringify(slide)};</script><script>`
  );
  const htmlPath = path.join(outDir, `${slide.id}.html`);
  fs.writeFileSync(htmlPath, html, "utf8");
  await page.goto(`file://${htmlPath.replaceAll("\\", "/")}`);
  await page.waitForTimeout(60);
  const stage = page.locator("#stage");
  await stage.screenshot({
    path: path.join(outDir, `${slide.id}.png`),
    type: "png",
  });
  fs.unlinkSync(htmlPath);
  console.log("rendered", slide.id, slide.text);
}

await browser.close();
