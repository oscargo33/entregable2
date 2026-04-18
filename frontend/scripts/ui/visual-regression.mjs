import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";
import { PNG } from "pngjs";
import pixelmatch from "pixelmatch";

const BASE_URL = process.env.BASE_URL || "http://127.0.0.1:8080";
const PAGES = [
  { path: "/", name: "dashboard" },
  { path: "/production", name: "production" },
  { path: "/machines", name: "machines" },
  { path: "/orders/12", name: "order-detail" },
];

const ROOT = path.resolve(process.cwd(), "scripts", "ui");
const BASELINE_DIR = path.join(ROOT, "baseline");
const CURRENT_DIR = path.join(ROOT, "current");
const DIFF_DIR = path.join(ROOT, "diff");

for (const dir of [BASELINE_DIR, CURRENT_DIR, DIFF_DIR]) {
  if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
}

async function capture(page, target, outputPath) {
  await page.goto(`${BASE_URL}${target.path}`, { waitUntil: "networkidle" });
  await page.setViewportSize({ width: 1366, height: 900 });
  await page.screenshot({ path: outputPath, fullPage: true });
}

function compare(name) {
  const baselinePath = path.join(BASELINE_DIR, `${name}.png`);
  const currentPath = path.join(CURRENT_DIR, `${name}.png`);
  const diffPath = path.join(DIFF_DIR, `${name}.png`);

  if (!fs.existsSync(baselinePath)) {
    fs.copyFileSync(currentPath, baselinePath);
    return { createdBaseline: true, mismatchRatio: 0 };
  }

  const baseline = PNG.sync.read(fs.readFileSync(baselinePath));
  const current = PNG.sync.read(fs.readFileSync(currentPath));

  if (baseline.width !== current.width || baseline.height !== current.height) {
    return { createdBaseline: false, mismatchRatio: 1 };
  }

  const diff = new PNG({ width: baseline.width, height: baseline.height });
  const mismatchPixels = pixelmatch(
    baseline.data,
    current.data,
    diff.data,
    baseline.width,
    baseline.height,
    { threshold: 0.15 }
  );

  const mismatchRatio = mismatchPixels / (baseline.width * baseline.height);
  fs.writeFileSync(diffPath, PNG.sync.write(diff));
  return { createdBaseline: false, mismatchRatio };
}

async function main() {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const failures = [];

  for (const item of PAGES) {
    const outputPath = path.join(CURRENT_DIR, `${item.name}.png`);
    await capture(page, item, outputPath);

    const result = compare(item.name);
    if (!result.createdBaseline && result.mismatchRatio > 0.015) {
      failures.push({ page: item.name, mismatchRatio: result.mismatchRatio });
    }
  }

  await browser.close();

  if (failures.length) {
    console.error("Visual regression failed:");
    for (const fail of failures) {
      console.error(`- ${fail.page}: mismatch ${(fail.mismatchRatio * 100).toFixed(2)}%`);
    }
    process.exit(1);
  }

  console.log("Visual regression passed.");
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
