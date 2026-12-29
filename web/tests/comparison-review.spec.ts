import { test, expect, type Page } from "@playwright/test";
import { semanticExample, counts } from "./semantic-example";
import { exampleComparison } from "./comparison-example";

async function load(page: Page, value: unknown) {
  await page.getByLabel("Comparison JSON").setInputFiles({
    name: "local.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify(value)),
  });
}

async function fits(page: Page) {
  const overflow = await page.evaluate(() => {
    const width = document.documentElement.clientWidth;
    return Array.from(
      document.querySelectorAll(
        "main button, main summary, main select, main input[type=search], main code",
      ),
    )
      .filter((node) => {
        const r = node.getBoundingClientRect();
        return r.width && (r.x < -1 || r.right > width + 1);
      })
      .map((node) => node.textContent?.slice(0, 80));
  });
  expect(overflow).toEqual([]);
  expect(
    await page.evaluate(
      () =>
        document.documentElement.scrollWidth -
        document.documentElement.clientWidth,
    ),
  ).toBeLessThanOrEqual(1);
}

test("comparison separates recoveries, withheld paths, limits and uncertain picks", async ({
  page,
}) => {
  const network: string[] = [];
  page.on("request", (r) => {
    if (r.method() !== "GET" || r.url().includes("/api/"))
      network.push(r.url());
  });
  await page.goto("/?compare");
  await load(page, semanticExample());
  await expect(
    page.getByRole("heading", { name: "checkout", exact: true }),
  ).toBeFocused();
  const rows = page.locator(".comparison-row"),
    filter = page.getByLabel("Show tests");
  await expect(rows).toHaveCount(6);
  await filter.selectOption("recovered");
  await expect(rows).toHaveCount(1);
  await expect(rows.first()).toContainText("test_discount");
  const summary = rows.first().locator(":scope > summary");
  await summary.press("Enter");
  await expect(rows.first()).toContainText("bound checkout method");
  await expect(rows.first()).toContainText("demo/checkout.py:11–12");
  await expect(rows.first()).toContainText("demo/checkout.py:15–17");
  await page.getByRole("button", { name: "Back to test" }).press("Enter");
  await expect(summary).toBeFocused();
  await filter.selectOption("removed");
  await expect(rows).toHaveCount(1);
  await expect(summary).toContainText("No longer recommended");
  await summary.press("Enter");
  await expect(rows.first()).toContainText("Withheld evidence");
  await expect(rows.first()).toContainText("Preview returns");
  await page.keyboard.press("Escape");
  await expect(summary).toBeFocused();
  await filter.selectOption("uncertain");
  await expect(rows.first()).toContainText("test_callback");
  await page.getByRole("button", { name: "Top 1", exact: true }).press("Enter");
  await expect(rows).toHaveCount(0);
  await filter.selectOption("displaced");
  await expect(rows.first()).toContainText("test_receipt");
  await expect(rows.first()).toContainText("Displaced");
  await filter.selectOption("missed");
  await expect(rows).toHaveCount(2);
  await filter.selectOption("membership");
  await expect(rows).toHaveCount(2);
  await fits(page);
  expect(network).toEqual([]);
});

test("comparison keyboard navigation and invalid reimports keep context", async ({
  page,
}) => {
  await page.goto("/?compare");
  const input = semanticExample(425);
  input.repository = "<svg onload=alert(1)>" + "long-repository.".repeat(55);
  input.rows.at(-1)!.test =
    "demo/tests/test_checkout.py::test_" + "nested_".repeat(220);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await load(page, input);
  await expect(page.getByRole("status")).toContainText("1–25 of 425");
  const search = page.getByRole("searchbox");
  await page.getByRole("button", { name: "Next", exact: true }).press("Enter");
  const summaries = page.locator(".comparison-row > summary");
  await summaries.first().press("ArrowDown");
  await expect(summaries.nth(1)).toBeFocused();
  await page.keyboard.press("End");
  await expect(summaries.last()).toBeFocused();
  for (let i = 0; i < 3; i++) {
    await page.keyboard.press("Enter");
    await page.keyboard.press("Escape");
  }
  await expect(summaries.last()).toBeFocused();
  await search.fill("nested_");
  await expect(summaries).toHaveCount(1);
  await summaries.first().press("Enter");
  await page.setViewportSize({ width: 320, height: 670 });
  await fits(page);
  await expect(page.locator(".comparison svg[onload]")).toHaveCount(0);
  await load(page, { ...input, version: "future-v9" });
  await expect(page.getByRole("alert")).toContainText("Still showing");
  await expect(
    page.getByRole("button", { name: "Open comparison" }),
  ).toBeFocused();
  await expect(search).toHaveValue("nested_");
  await expect(page.locator(".comparison-row[open]")).toHaveCount(1);
  await load(page, exampleComparison());
  await expect(
    page.getByRole("heading", { name: "discount", exact: true }),
  ).toBeFocused();
  await expect(search).toHaveValue("");
  await expect(page.locator(".comparison-row[open]")).toHaveCount(0);
  expect(errors).toEqual([]);
});

test("tablet review exposes missing history without inventing a path", async ({
  page,
}) => {
  await page.setViewportSize({ width: 780, height: 960 });
  await page.goto("/?compare");
  await page.getByRole("button", { name: "Switch to dark theme" }).click();
  const input = semanticExample();
  input.reference = "shipped";
  input.evidence.reference = { source: null, edges: {} };
  for (const row of input.rows) row.reference.witness = null;
  await load(page, input);
  await page.locator(".comparison-row > summary").nth(1).click();
  const first = page.locator(".comparison-proof").first();
  await expect(first).toContainText("Historical witness unavailable");
  await expect(first).toContainText("Rank 1");
  await expect(first.locator("ol")).toHaveCount(0);
  await fits(page);
  await load(page, semanticExample(0));
  await expect(page.getByText("No tests in this pool.")).toBeVisible();
  const uncertain = semanticExample();
  for (const row of uncertain.rows) row.label = "uncertain";
  uncertain.budget_scores = counts(uncertain.rows);
  await load(page, uncertain);
  // The empty report also displays dashes. Wait for the replacement
  // rows before interacting with the new report's filter.
  const rows = page.locator(".comparison-row");
  await expect(rows).toHaveCount(uncertain.rows.length);
  await expect(page.locator(".comparison-stats").first()).toContainText("—");
  const filter = page.getByLabel("Show tests");
  await filter.selectOption("uncertain");
  await expect(filter).toHaveValue("uncertain");
  await expect(rows).toHaveCount(3);
});
