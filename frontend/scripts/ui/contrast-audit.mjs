import { chromium } from "playwright";

const BASE_URL = process.env.BASE_URL || "http://127.0.0.1:8080";
const PAGES = ["/", "/production", "/machines", "/orders/12"];
const SMALL_TEXT_MAX_PX = 14;
const SMALL_TEXT_MIN_RATIO = 7;
const NORMAL_TEXT_MIN_RATIO = 4.5;

function luminance([r, g, b]) {
  const transformed = [r, g, b].map((v) => {
    const x = v / 255;
    return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * transformed[0] + 0.7152 * transformed[1] + 0.0722 * transformed[2];
}

function contrast(c1, c2) {
  const l1 = luminance(c1);
  const l2 = luminance(c2);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

async function auditPage(page, url) {
  return page.evaluate(
    ({ SMALL_TEXT_MAX_PX, SMALL_TEXT_MIN_RATIO, NORMAL_TEXT_MIN_RATIO }) => {
      function parseRgb(input) {
        const match = input.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/i);
        return match ? [Number(match[1]), Number(match[2]), Number(match[3])] : null;
      }

      function ratio(c1, c2) {
        const lum = (rgb) => {
          const transformed = rgb.map((v) => {
            const x = v / 255;
            return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);
          });
          return 0.2126 * transformed[0] + 0.7152 * transformed[1] + 0.0722 * transformed[2];
        };
        const l1 = lum(c1);
        const l2 = lum(c2);
        return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
      }

      const failures = [];
      const candidates = Array.from(document.querySelectorAll("body *")).filter((el) => {
        const text = (el.textContent || "").trim();
        if (!text) return false;
        const styles = getComputedStyle(el);
        return styles.display !== "none" && styles.visibility !== "hidden";
      });

      for (const el of candidates) {
        const styles = getComputedStyle(el);
        const fg = parseRgb(styles.color);
        if (!fg) continue;

        let bg = parseRgb(styles.backgroundColor);
        let current = el;
        while ((!bg || styles.backgroundColor === "rgba(0, 0, 0, 0)") && current && current !== document.documentElement) {
          current = current.parentElement;
          if (!current) break;
          const parentBg = getComputedStyle(current).backgroundColor;
          const parsed = parseRgb(parentBg);
          if (parsed && parentBg !== "rgba(0, 0, 0, 0)") {
            bg = parsed;
            break;
          }
        }

        if (!bg) bg = [16, 19, 29];

        const fontSize = parseFloat(styles.fontSize || "16");
        const minRatio = fontSize <= SMALL_TEXT_MAX_PX ? SMALL_TEXT_MIN_RATIO : NORMAL_TEXT_MIN_RATIO;
        const currentRatio = ratio(fg, bg);

        if (currentRatio < minRatio) {
          failures.push({
            text: (el.textContent || "").trim().slice(0, 60),
            className: el.className,
            fontSize: styles.fontSize,
            ratio: Number(currentRatio.toFixed(2)),
            minRatio,
          });
        }
      }

      return failures;
    },
    { SMALL_TEXT_MAX_PX, SMALL_TEXT_MIN_RATIO, NORMAL_TEXT_MIN_RATIO }
  );
}

async function main() {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const report = [];

  for (const path of PAGES) {
    const url = `${BASE_URL}${path}`;
    await page.goto(url, { waitUntil: "networkidle" });
    const failures = await auditPage(page, url);
    if (failures.length) {
      report.push({ url, failures: failures.slice(0, 20) });
    }
  }

  await browser.close();

  if (report.length) {
    console.error("Contrast audit failed:");
    for (const item of report) {
      console.error(`- ${item.url}`);
      for (const fail of item.failures) {
        console.error(`  ratio ${fail.ratio} < ${fail.minRatio} | ${fail.fontSize} | ${fail.text}`);
      }
    }
    process.exit(1);
  }

  console.log("Contrast audit passed on all target pages.");
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
