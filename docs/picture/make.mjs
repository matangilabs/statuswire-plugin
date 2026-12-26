// Run: node docs/picture/make.mjs   (draws docs/images/ again from scene.html and data.json)
// It needs Playwright with Chromium, and ffmpeg. The plugin itself needs neither.
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { extname, join } from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const HERE = import.meta.dirname, OUT = join(HERE, "../images");
const TYPES = { ".html": "text/html", ".json": "application/json", ".png": "image/png", ".woff2": "font/woff2" };
const FPS = 10, END = 10.2, HOLD = 6; // seconds: when the story is told, and how long the answer stays

const PICTURES = [
  { pic: "demo", w: 900, h: 510, scale: 4 / 3, moves: true },
  { pic: "demo", w: 400, h: 575, scale: 2, moves: true, phone: true },
  { pic: "us-or-them", w: 640, h: 416, scale: 2 },
  { pic: "project", w: 640, h: 416, scale: 2 },
  { pic: "catalogue", w: 900, h: 432, scale: 2 },
  { pic: "catalogue", w: 400, h: 722, scale: 2, phone: true },
];

const server = createServer((req, res) => {
  const { pathname } = new URL(req.url, "http://localhost");
  try {
    const body = readFileSync(join(HERE, pathname));
    res.writeHead(200, { "content-type": TYPES[extname(pathname)] ?? "text/plain" }).end(body);
  } catch {
    res.writeHead(404).end();
  }
}).listen(0, "127.0.0.1");
await new Promise((done) => server.once("listening", done));

const ffmpeg = (...args) => execFileSync("ffmpeg", ["-v", "error", "-y", ...args]);
const browser = await chromium.launch();
await Promise.all(PICTURES.flatMap((p) => ["light", "dark"].map((theme) => ({ ...p, theme }))).map(async ({ pic, w, h, scale, theme, moves, phone }) => {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  await page.goto(`http://127.0.0.1:${server.address().port}/scene.html?pic=${pic}&theme=${theme}${phone ? "&phone" : ""}`);
  await page.waitForFunction("window.ready");
  const name = join(OUT, `${pic}${phone ? "-phone" : ""}-${theme}`), dir = mkdtempSync(join(tmpdir(), "picture-"));
  await page.screenshot({ path: join(dir, "still.png") });
  ffmpeg("-i", join(dir, "still.png"), "-quality", "88", `${name}.webp`);
  if (moves) {
    for (let k = 0; k <= END * FPS; k++) {
      await page.evaluate((t) => window.draw(t), k / FPS);
      await page.screenshot({ path: join(dir, `${String(k).padStart(4, "0")}.png`) });
    }
    ffmpeg("-framerate", String(FPS), "-i", join(dir, "%04d.png"), "-vf",
      `tpad=stop_mode=clone:stop_duration=${HOLD},split[a][b];[a]palettegen=max_colors=96:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle`, `${name}.gif`);
  }
  rmSync(dir, { recursive: true });
  await page.close();
}));
await browser.close();
server.close();
