import { chromium } from "playwright";

const BASE_URL = process.env.BASE_URL || "http://127.0.0.1:8080";
const PAGES = ["/", "/production", "/machines", "/orders/12"];
const TAB_STEPS = 18;

async function auditKeyboard(page) {
  const focusHistory = [];

  for (let i = 0; i < TAB_STEPS; i += 1) {
    await page.keyboard.press("Tab");
    const focused = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) {
        return null;
      }
      const styles = getComputedStyle(el);
      return {
        tag: el.tagName,
        id: el.id || "",
        className: (el.className || "").toString(),
        text: (el.textContent || "").trim().slice(0, 40),
        outlineStyle: styles.outlineStyle,
        outlineWidth: styles.outlineWidth,
        visibility: styles.visibility,
        display: styles.display,
      };
    });

    if (focused) {
      focusHistory.push(focused);
    }
  }

  const invisible = focusHistory.filter((entry) => entry.visibility === "hidden" || entry.display === "none");
  const withoutOutline = focusHistory.filter((entry) => entry.outlineStyle === "none" || entry.outlineWidth === "0px");

  return {
    totalFocusStops: focusHistory.length,
    invisible,
    withoutOutline,
  };
}

async function main() {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const failures = [];

  for (const path of PAGES) {
    const url = `${BASE_URL}${path}`;
    await page.goto(url, { waitUntil: "networkidle" });
    const report = await auditKeyboard(page);

    if (report.totalFocusStops < 5 || report.invisible.length > 0 || report.withoutOutline.length > 0) {
      failures.push({ url, report });
    }
  }

  await browser.close();

  if (failures.length) {
    console.error("Keyboard audit failed:");
    for (const fail of failures) {
      console.error(`- ${fail.url}`);
      console.error(`  focus stops: ${fail.report.totalFocusStops}`);
      if (fail.report.invisible.length) {
        console.error(`  invisible focused elements: ${fail.report.invisible.length}`);
      }
      if (fail.report.withoutOutline.length) {
        console.error(`  focused elements without visible outline: ${fail.report.withoutOutline.length}`);
      }
    }
    process.exit(1);
  }

  console.log("Keyboard audit passed on all target pages.");
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
