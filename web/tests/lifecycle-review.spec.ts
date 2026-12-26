import { test, expect, type Page } from "@playwright/test";
import { loadDemo } from "./helpers";
import { semanticExample } from "./semantic-example";

async function demo(page: Page) {
  await page.goto("/?compare");
  await page.getByRole("button", { name: "Explore example" }).press("Enter");
  await expect(
    page.getByRole("heading", { name: "Report settings" }),
  ).toBeFocused();
}

test("offline example separates two recoveries, one bypass and a blocked test", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.method() !== "GET" || r.url().includes("/api/"))
      requests.push(r.url());
  });
  await demo(page);
  await expect(page.locator(".comparison-note")).toContainText(
    "Authored example",
  );
  const rows = page.locator(".comparison-row");
  const filter = page.getByLabel("Show tests");
  for (const [value, count] of Object.entries({
    selected: 4,
    recovered: 2,
    removed: 1,
    unnecessary: 1,
    conditional: 1,
    blocked: 2,
    excess: 0,
    decision: 5,
    evidence: 0,
    missed: 1,
    uncertain: 1,
  })) {
    await filter.selectOption(value);
    await expect(rows).toHaveCount(count);
  }
  await filter.selectOption("conditional");
  await rows.first().locator("summary").press("Enter");
  await expect(rows.first()).toContainText("pytest 7.4.4");
  await expect(rows.first()).toContainText("Conditional delivery");
  await filter.selectOption("removed");
  await rows.locator("summary").press("Enter");
  await expect(rows).toContainText("Bypassed operation");
  await expect(rows).toContainText("Withheld evidence");
  await filter.selectOption("missed");
  await rows.locator("summary").press("Enter");
  await expect(rows).toContainText("Dynamic getattr");
  await expect(rows).toContainText("First unsupported step");
  await expect(rows).toContainText("tests/test_report.py:20");
  await expect(rows.locator(".lifecycle-steps")).toHaveCount(0);
  await filter.selectOption("all");
  await page.getByRole("button", { name: "Top 1", exact: true }).click();
  await expect(rows.nth(1)).toContainText("test_defaults");
  await expect(rows.nth(1)).toContainText("Displaced");
  await page.getByRole("button", { name: "Top 3", exact: true }).click();
  await expect(rows.nth(3)).toContainText("test_preview");
  await filter.selectOption("selected");
  await expect(rows).toHaveCount(3);
  expect(requests).toEqual([]);
});

test("revision-specific source navigation keeps focus, filters, budget and scroll", async ({
  page,
}) => {
  await demo(page);
  await page.getByRole("button", { name: "Top 1", exact: true }).click();
  await page
    .getByRole("button", { name: "Recovered 1", exact: true })
    .press("Enter");
  const summary = page.locator(".comparison-row > summary");
  await summary.press("Enter");
  const steps = page.locator(".lifecycle-steps");
  await expect(steps).toContainText("Return");
  await expect(steps).toContainText("Invocation");
  const position = () => page.evaluate(() => window.scrollY);
  for (const side of ["Base", "Head"]) {
    await page.getByRole("button", { name: side, exact: true }).click();
    const step = steps.getByRole("button", { name: /Changed operation/ });
    await step.evaluate((el) => el.scrollIntoView({ block: "center" }));
    await step.focus();
    const before = await position();
    await page.keyboard.press("Enter");
    const dialog = page.getByRole("dialog");
    await expect(dialog).toContainText(side);
    await expect(dialog).toContainText("reports/plugin.py:3");
    await expect(dialog).toContainText(side === "Base" ? "False" : "True");
    await page.keyboard.press("Escape");
    await expect(dialog).toHaveCount(0);
    await expect(step).toBeFocused();
    await expect.poll(position).toBe(before);
  }
  await page.keyboard.press("Escape");
  await expect(summary).toBeFocused();
  await expect(page.getByLabel("Show tests")).toHaveValue("recovered");
  await expect(
    page.getByRole("button", { name: "Top 1", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
});

test("comparison sorting uses the visible budget and keeps full ranks", async ({
  page,
}) => {
  await page.goto("/?compare");
  const fixture = semanticExample();
  fixture.rows.reverse();
  await page.getByLabel("Comparison JSON").setInputFiles({
    name: "case.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify(fixture)),
  });
  const rows = page.locator(".comparison-row");
  await expect(rows.first()).toContainText("test_discount");
  await page.getByRole("button", { name: "Top 1", exact: true }).click();
  await expect(rows.nth(1)).toContainText("test_receipt");
  await expect(rows.nth(1)).toContainText("Candidate rank 2");
  await page.getByLabel("Show tests").selectOption("selected");
  await expect(rows).toHaveCount(1);
});

test("ordinary recommendations expose the trail while keeping analysis ranks", async ({
  page,
}) => {
  await loadDemo(page);
  await page.getByRole("button", { name: "Trace view" }).press("Enter");
  await expect(page.locator(".trace-tools")).toContainText("Unselected tests");
  await page.getByRole("button", { name: "Resolved calls 3" }).click();
  await expect(page.getByLabel("Explanation", { exact: true })).toHaveValue(
    "resolved",
  );
  const rows = page.locator(".test-row");
  await expect(rows.last().locator(".inline-trail")).toContainText("checkout");
  await expect(rows.last()).toContainText("Analysis rank 03");
  await expect(rows.last()).not.toContainText("affected");
  await page.getByLabel("Review limit").selectOption("1");
  await expect(rows).toHaveCount(1);
  await page.getByRole("button", { name: "Trace view" }).press("Enter");
  await expect(page.locator(".inline-trail")).toHaveCount(0);
});

test("a stale asynchronous upload cannot replace a newer review", async ({
  page,
}) => {
  await demo(page);
  await page.evaluate(() => {
    const load = File.prototype.arrayBuffer;
    File.prototype.arrayBuffer = async function () {
      if (this.name === "slow.json") {
        await new Promise<void>((resolve) =>
          window.addEventListener("continue-file", () => resolve(), {
            once: true,
          }),
        );
      }
      return load.call(this);
    };
  });
  const input = page.getByLabel("Comparison JSON");
  const upload = async (name: string, contents: string) =>
    input.setInputFiles({
      name,
      mimeType: "application/json",
      buffer: Buffer.from(contents),
    });
  await upload(
    "slow.json",
    JSON.stringify({ ...semanticExample(), case: "older" }),
  );
  await expect(
    page.getByRole("button", { name: "Open comparison" }),
  ).toBeDisabled();
  await upload(
    "newer.json",
    JSON.stringify({ ...semanticExample(), case: "current" }),
  );
  await expect(page.getByRole("heading", { name: "current" })).toBeFocused();
  await page.evaluate(() => window.dispatchEvent(new Event("continue-file")));
  await upload("broken.json", "{}");
  await expect(page.getByRole("alert")).toContainText(
    "Still showing newer.json",
  );
  await expect(page.getByRole("heading", { name: "current" })).toBeVisible();
});

test("source and dashboard stay within every requested viewport", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  const check = async () => {
    for (const width of [320, 360, 390, 768, 1024, 1280, 1440, 1920]) {
      await page.setViewportSize({ width, height: 880 });
      const problem = await page.evaluate(() => {
        const viewport = document.documentElement.clientWidth;
        const controls = document.querySelectorAll(
          "main button,main select,main summary,main pre",
        );
        return [
          document.documentElement.scrollWidth - viewport,
          ...Array.from(controls)
            .filter((el) => {
              const r = el.getBoundingClientRect();
              return r.width > 0 && (r.x < -1 || r.right > viewport + 1);
            })
            .map((el) => el.textContent?.slice(0, 50)),
        ];
      });
      expect(problem, String(width)).toEqual([0]);
    }
  };
  for (const colorScheme of ["dark", "light"] as const) {
    await page.emulateMedia({ colorScheme });
    await demo(page);
    await page.locator(".comparison-row > summary").first().click();
    await check();
    await page.getByRole("button", { name: /Changed operation/ }).click();
    await check();
    await page.keyboard.press("Escape");
    await loadDemo(page);
    await page.getByRole("button", { name: "Trace view" }).click();
    await check();
  }
});

test("compact explorer tabs fit wider text at 320 pixels", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 880 });
  await loadDemo(page);
  await page.addStyleTag({
    content: ".view-toggle button { font-size: 21px; }",
  });
  const nav = page.getByRole("navigation", { name: "Explorer view" });
  for (const tab of await nav.getByRole("button").all()) {
    const box = (await tab.boundingBox())!;
    expect(box.height).toBeGreaterThanOrEqual(44);
    expect(box.x + box.width).toBeLessThanOrEqual(320);
  }
  await nav.getByRole("button", { name: /^Changes \d+$/ }).click();
  await expect(
    nav.getByRole("button", { name: /^Changes \d+$/ }),
  ).toHaveAttribute("aria-pressed", "true");
});
