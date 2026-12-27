// Development diagnostics on the bundled Cachetools fixture. The server must be
// a local CodeImpact Vite instance. No PR is opened and no data is uploaded.
import { chromium } from "playwright";
import fs from "node:fs";
const large = fs.readFileSync("tests/quality/fixtures/large.json", "utf8");
const port = process.env.CODEIMPACT_WEB_PORT ?? "5173";
if (!/^\d{1,5}$/.test(port) || Number(port) > 65535 || Number(port) < 1)
  throw new Error("Invalid local port");
const url = "http://127.0.0.1:" + port;
(async () => {
  const browser = await chromium.launch({
    channel: "chromium",
    args: ["--disable-gpu"],
  });
  console.log(browser.version());
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
    reducedMotion: "reduce",
    colorScheme: "light",
  });
  await page.route("**/api/config", (r) =>
    r.fulfill({ json: { access_required: false } }),
  );
  const file = {
    name: "large.json",
    mimeType: "application/json",
    buffer: Buffer.from(large),
  };
  page.on("pageerror", (e) => console.error(e.message));
  page.setDefaultTimeout(5000);
  const sample = [];
  for (let i = 0; i < 6; i++) {
    const observation = {};
    await page.goto(url);
    await page.getByRole("button", { name: "Load demo" }).waitFor();
    Object.assign(
      observation,
      await page.evaluate(async (data) => {
        const { validateSavedReport } = await import("/src/saved-report.ts");
        const t = performance.now(),
          report = JSON.parse(data),
          read = performance.now();
        validateSavedReport(report);
        return { parse: read - t, contract: performance.now() - read };
      }, large),
    );
    const lag = async (name, act, wait) => {
      const t = await page.evaluate(() => performance.now());
      await act();
      if (wait) await wait();
      observation[name] = await page.evaluate(async (start) => {
        await new Promise(requestAnimationFrame);
        await new Promise(requestAnimationFrame);
        return performance.now() - start;
      }, t);
    };
    const btn = (name) => page.getByRole("button", { name, exact: true });
    const rows = page.locator(".test-row"),
      search = page.getByLabel("Search tests", { exact: true });
    await lag(
      "import",
      () => page.getByLabel("Saved report JSON").setInputFiles(file),
      () => rows.first().waitFor(),
    );
    await lag("search", () => search.fill("test_lfu.py"));
    await search.fill("");
    await lag("filter", () =>
      page.getByLabel("Explanation", { exact: true }).selectOption("changed"),
    );
    await page.getByLabel("Explanation", { exact: true }).selectOption("all");
    await lag("selection", () => rows.nth(1).click());
    await lag(
      "expand",
      () => btn("Trace view").click(),
      () => page.locator(".inline-trail").first().waitFor(),
    );
    await lag(
      "map",
      () => btn("Map").click(),
      () => page.locator(".react-flow__node").first().waitFor(),
    );
    observation.heap = await page.evaluate(
      () => performance.memory?.usedJSHeapSize / 1048576,
    );
    await page.goto(url + "/?compare");
    await btn("Investigate rates").waitFor();
    await lag(
      "compare",
      () => btn("Investigate rates").click(),
      () => page.locator(".atlas-row").first().waitFor(),
    );
    console.log(JSON.stringify(observation));
    if (i) sample.push(observation);
  }
  const medians = Object.fromEntries(
    Object.keys(sample[0]).map((k) => [
      k,
      sample.map((entry) => entry[k]).sort((a, b) => a - b)[2],
    ]),
  );
  console.log(JSON.stringify({ medians }));
  await browser.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
