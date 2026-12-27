// Optional portfolio capture. Use a local CodeImpact development server. The
// only upload is the disconnected, authored example below. No PR is submitted.
import { chromium } from "playwright";
import { mkdirSync } from "node:fs";
import { resolve } from "node:path";

const port = process.env.CODEIMPACT_WEB_PORT ?? "5173";
if (!/^\d{1,5}$/.test(port) || Number(port) > 65535 || Number(port) < 1)
  throw new Error("Invalid local port");
if (!process.argv[2]) throw new Error("Supply a new output directory.");
const out = resolve(process.argv[2]);
mkdirSync(out);
const baseURL = "http://127.0.0.1:" + port;
const browser = await chromium.launch({
  channel: "chromium",
  args: ["--disable-gpu"],
});
try {
  const errors = [];
  const page = await browser.newPage({
    baseURL,
    viewport: { width: 1440, height: 858 },
    colorScheme: "light",
    reducedMotion: "reduce",
    serviceWorkers: "block",
  });
  page.on("pageerror", (e) => errors.push(e.message));
  await page.route("**/*", (r) => {
    const u = new URL(r.request().url());
    if (
      u.origin !== baseURL ||
      (u.pathname.startsWith("/api/") &&
        !["/api/config", "/api/demo", "/api/analyze"].includes(u.pathname))
    ) {
      errors.push("Unexpected request");
      return r.abort();
    }
    return r.continue();
  });
  const button = (name) => page.getByRole("button", { name, exact: true });
  const rows = page.locator(".test-row");
  const capture = async (name, atTop = true) => {
    await page.mouse.move(0, 0);
    await page.evaluate(async (top) => {
      if (top) window.scrollTo(0, 0);
      await document.fonts.ready;
      let prior = "",
        count = 0;
      for (let i = 0; i < 90; i++) {
        await new Promise(requestAnimationFrame);
        const signature = JSON.stringify(
          [
            ...document.querySelectorAll(
              "main,.explorer-layout,.react-flow__viewport,.react-flow__node,dialog[open],.atlas-detail",
            ),
          ].map((el) => {
            const r = el.getBoundingClientRect();
            return [
              r.x,
              r.y,
              r.width,
              r.height,
              el.scrollTop,
              getComputedStyle(el).transform,
            ];
          }),
        );
        if (signature === prior) count++;
        else count = 0;
        if (count > 4) return;
        prior = signature;
      }
      throw new Error("Unstable layout");
    }, atTop);
    if (
      await page.evaluate(
        () => document.documentElement.scrollWidth > innerWidth,
      )
    )
      throw new Error("Horizontal page overflow");
    if (errors.length) throw new Error(errors.join("; "));
    await page.screenshot({
      fullPage: /^(03|04|06|07|08|11|12|15|20)-/.test(name),
      path: resolve(out, name + ".png"),
      animations: "disabled",
      scale: "css",
      caret: "hide",
    });
    console.log(name);
  };
  const theme = async (colorScheme) => {
    await page.emulateMedia({ colorScheme });
    await page.locator('html[data-theme="' + colorScheme + '"]').waitFor();
  };
  const compare = async (name, filter) => {
    await page.goto("/?compare");
    await button(name).click();
    await page.getByLabel("Show tests").selectOption(filter);
    await page.locator(".atlas-row").first().click();
    await page.locator(".atlas-terminal").waitFor();
  };
  await page.goto("/");
  await button("Load demo").waitFor();
  await capture("01-entry");
  await button("Use example URL").click();
  await capture("02-public-pr");
  await page.setViewportSize({ width: 1440, height: 1120 });
  await button("Load demo").click();
  await rows.last().waitFor();
  await capture("03-demo");
  await page.locator(".review-overview summary").click();
  await capture("04-overview");
  await page.locator(".review-overview summary").click();
  await page.setViewportSize({ width: 1440, height: 920 });
  await button("Refine tests").click();
  await page.getByLabel("Search dependency").fill("checkout");
  await page.getByLabel("Group results").selectOption("target");
  await capture("05-investigation");
  await button("Apply filters").click();
  await rows.last().click();
  await page.locator(".copy-references summary").click();
  await page.setViewportSize({ width: 1440, height: 1190 });
  await capture("06-evidence");
  await button("Open changed code").click();
  await page.getByRole("region", { name: "After source" }).waitFor();
  await page.setViewportSize({ width: 1440, height: 1190 });
  await capture("07-source");
  await theme("dark");
  await button("Focus path in Map").click();
  await page.locator(".react-flow__node").nth(3).waitFor();
  await button("Fit view").click();
  await capture("08-impact-map");
  await button("Review plan").click();
  await button("Mark reviewed").click();
  await button("Next pending").click();
  await button("Flag follow-up").click();
  await page.getByLabel("Review status").selectOption("all");
  await page.getByText("Review checklist", { exact: true }).click();
  await page.getByRole("checkbox").first().check();
  await capture("10-review-plan");
  await page.keyboard.press("Escape");
  await theme("light");
  await page.goto("/");
  const head = {
    files: {
      "calendar.py": "def rate(): return 2\n",
      "tests/test_catalog.py": "def test_quantity(): pass\n",
    },
  };
  const base = {
    files: { ...head.files, "calendar.py": "def rate(): return 1\n" },
  };
  await page.getByLabel("Upload snapshot JSON").setInputFiles({
    name: "separate.json",
    mimeType: "application/json",
    buffer: Buffer.from(
      JSON.stringify({
        label: "Calendar rates · no path from the catalog test",
        base,
        head,
      }),
    ),
  });
  await page.getByRole("region", { name: "Coverage gaps" }).waitFor();
  await capture("11-empty");
  await page.goto("/?compare");
  await button("Trace callable").waitFor();
  await capture("12-comparison");
  await button("Inspect collision").click();
  await capture("13-collision");
  await page.keyboard.press("Escape");
  await page.setViewportSize({ width: 1440, height: 1150 });
  // End a partial timeline between full steps, never across a line of source.
  async function endAtStep(index) {
    const bottom = await page
      .locator(".atlas-steps li")
      .nth(index - 1)
      .evaluate((el) => el.getBoundingClientRect().bottom);
    await page.setViewportSize({ width: 1440, height: Math.ceil(bottom) });
  }
  await compare("Trace callable", "recovered");
  await endAtStep(4);
  await capture("17-recovered");
  await page
    .locator(".atlas-grid")
    .evaluate((e) => e.scrollIntoView({ block: "start" }));
  await endAtStep(11);
  await capture("09-trace", false);
  await page.locator(".atlas-steps button").last().click();
  await page.getByRole("dialog").waitFor();
  await capture("18-expression", false);
  await theme("dark");
  await compare("Inspect plugin", "conditional");
  await endAtStep(1);
  await capture("14-conditional");
  await compare("Check withdrawals", "removed");
  await endAtStep(4);
  await capture("19-withdrawals");
  await page.goto("/?compare");
  await button("Investigate misses").click();
  await page.locator(".horizon-questions summary").click();
  await page.getByLabel("Show tests").selectOption("missed");
  await page.locator(".atlas-row").nth(1).waitFor();
  await page.setViewportSize({ width: 1440, height: 1380 });
  await capture("21-assistance");
  await page.setViewportSize({ width: 390, height: 1060 });
  await page.goto("/");
  await button("Load demo").click();
  await rows.last().waitFor();
  await capture("15-mobile-queue");
  await page.setViewportSize({ width: 390, height: 935 });
  await rows.last().click();
  await page.locator(".evidence-back").waitFor();
  await capture("16-mobile-investigation", false);
  await theme("light");
  await page.goto("/");
  await button("Load demo").waitFor();
  await capture("20-mobile-entry");
} finally {
  await browser.close();
}
