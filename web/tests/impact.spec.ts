import { test, expect, type Page } from "@playwright/test";
import { readFile } from "node:fs/promises";
import type { Report } from "../src/types";
import { loadDemo, openChangedCode } from "./helpers";
import { exampleComparison } from "./comparison-example";

const limit = (page: Page) => page.getByLabel("Review limit", { exact: true });
const search = (page: Page) =>
  page.getByRole("searchbox", { name: "Search tests" });
const noOverflow = async (page: Page) =>
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);

async function manyTests(page: Page): Promise<Report> {
  const code = Array.from(
    { length: 12 },
    (_, i) =>
      "def test_order_" + String(i).padStart(2, "0") + "(): return total(1)",
  ).join("\n");
  const snapshot = (tax: number) => ({
    files: {
      "orders.py": "def total(net): return net + " + tax + "\n",
      "test_orders.py": "from orders import total\n" + code + "\n",
    },
  });
  await page.goto("/");
  const response = page.waitForResponse("**/api/analyze");
  await page.getByLabel("Upload snapshot JSON").setInputFiles({
    name: "orders.json",
    mimeType: "application/json",
    buffer: Buffer.from(
      JSON.stringify({
        label: "Order totals",
        base: snapshot(5),
        head: snapshot(7),
      }),
    ),
  });
  const report = await (await response).json();
  await expect(page.locator(".test-row")).toHaveCount(12);
  return report;
}

test("review limit keeps analysis ranks before filters and export keeps every test", async ({
  page,
}) => {
  const report = await manyTests(page);
  const rows = page.locator(".test-row");
  const skipLink = page.getByRole("link", { name: "Skip to workspace" });
  await expect(
    page.getByRole("region", { name: "Change explorer" }),
  ).toBeFocused();
  await skipLink.focus();
  await expect(skipLink).toBeFocused();
  await expect(skipLink).toHaveCSS("clip-path", "none");
  await expect(skipLink).toBeInViewport({ ratio: 1 });
  await skipLink.press("Enter");
  await expect(page).toHaveURL(/#review-workspace$/);
  await expect(limit(page)).toHaveValue("all");
  for (const k of [1, 3, 5, 10]) {
    await limit(page).selectOption(String(k));
    await expect(rows).toHaveCount(k);
    await expect(page.getByRole("status")).toHaveText(k + " of 12 tests");
    await expect(page.locator(".results-bar")).toContainText(
      12 - k + " hidden",
    );
    expect(
      await rows.evaluateAll((nodes) =>
        nodes.map((n) => n.getAttribute("data-symbol")),
      ),
    ).toEqual(report.recommendations.slice(0, k).map((r) => r.symbol));
    await noOverflow(page);
  }
  await expect(page.locator(".panel-heading")).toContainText("review only");
  await search(page).fill("test_order_11");
  await expect(rows).toHaveCount(0);
  await expect(page.locator(".results-bar")).toContainText("12 hidden");
  await page.getByRole("button", { name: "Reset tests" }).click();
  await expect(limit(page)).toHaveValue("all");
  await rows.last().click();
  const back = page.getByRole("button", { name: "Back to results" });
  if (await back.isVisible()) await back.click();
  await limit(page).selectOption("3");
  await expect(page.getByText(/Selected test is outside/)).toBeVisible();
  const exportReady = page.waitForEvent("download");
  await page.getByRole("button", { name: "Export report" }).click();
  expect(
    JSON.parse(await readFile(await (await exportReady).path(), "utf8")),
  ).toEqual(report);
  await page.getByRole("button", { name: "Show selected test" }).press("Enter");
  await expect(rows.nth(11)).toBeFocused();
  await expect(limit(page)).toHaveValue("all");
});

test("return from another changed symbol restores the test, query, limit, sort and scroll", async ({
  page,
}) => {
  await manyTests(page);
  await search(page).fill("order");
  await limit(page).selectOption("10");
  await page.getByLabel("Sort tests").selectOption("name");
  await page
    .getByLabel("Explanation", { exact: true })
    .selectOption("resolved");
  const row = page.locator(".test-row").nth(8);
  await expect(row.locator(".reason-label")).toContainText("total");
  await row.evaluate((el) => el.scrollIntoView({ block: "center" }));
  await row.focus();
  const scroll = () =>
    page.locator(".test-list").evaluate((el) => [el.scrollTop, window.scrollY]);
  const position = await scroll();
  expect(Math.max(...position)).toBeGreaterThan(0);
  await row.press("Enter");
  await expect(page.locator(".recommendation-reason")).toContainText(
    "orders.py",
  );
  await openChangedCode(page);
  await expect(page.locator(".change-navigation > summary")).toContainText(
    "1 file · 2 symbols",
  );
  await page.locator(".change-row[aria-pressed=false]").first().click();
  await page
    .getByRole("button", { name: "Back to test", exact: true })
    .press("Enter");
  await expect(row).toBeFocused();
  await expect(row).toHaveAttribute("aria-pressed", "true");
  await expect(search(page)).toHaveValue("order");
  await expect(limit(page)).toHaveValue("10");
  await expect(page.getByLabel("Sort tests")).toHaveValue("name");
  await expect(page.getByLabel("Explanation", { exact: true })).toHaveValue(
    "resolved",
  );
  await expect.poll(scroll).toEqual(position);
  await noOverflow(page);
});

test("tablet review keeps the original ranking after sorting and explains the target", async ({
  page,
}) => {
  await page.setViewportSize({ width: 768, height: 1024 });
  await loadDemo(page);
  await limit(page).selectOption("1");
  await page.getByLabel("Sort tests").selectOption("priority");
  await expect(page.locator(".test-row")).toHaveCount(1);
  await expect(page.locator(".test-row")).toContainText("test_discount");
  await expect(page.locator(".reason-label")).toContainText("discount");
  await page.locator(".test-row").press("Enter");
  await expect(page.locator(".recommendation-reason")).toContainText(
    "shop/pricing.py",
  );
  await expect(page.locator(".revision-evidence")).toHaveCount(2);
  await noOverflow(page);
});

test("fallback explains the limit of module evidence in plain English", async ({
  page,
}) => {
  await page.goto("/");
  const snapshot = (value: number) => ({
    files: {
      "config.py": "RATE = " + value + "\n",
      "test_config.py": "import config\ndef test_rate(): return config.RATE\n",
    },
  });
  await page.getByLabel("Upload snapshot JSON").setInputFiles({
    name: "fallback.json",
    mimeType: "application/json",
    buffer: Buffer.from(
      JSON.stringify({
        label: "Default rate",
        base: snapshot(5),
        head: snapshot(6),
      }),
    ),
  });
  await expect(page.locator(".test-row")).toContainText("config.py");
  await page.locator(".test-row").press("Enter");
  await expect(page.locator(".recommendation-reason")).toContainText(
    "does not establish",
  );
  await expect(page.locator(".recommendation-reason")).toContainText(
    "config.py",
  );
  await noOverflow(page);
});

test("phone evidence returns to a tapped row at the original scroll position", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await manyTests(page);
  const row = page.locator(".test-row").nth(7);
  await row.evaluate((el) => el.scrollIntoView({ block: "center" }));
  const scroll = () => page.evaluate(() => window.scrollY);
  const position = await scroll();
  await row.click();
  await page.getByRole("button", { name: "Back to results" }).click();
  await expect(row).toBeFocused();
  await expect.poll(scroll).toEqual(position);
});

test("offline comparison is separate, searchable, and rejects stale or oversized data", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (request) => {
    if (request.url().includes("/api/") || request.method() !== "GET")
      requests.push(request.url());
  });
  await page.goto("/?compare");
  await expect(
    page.getByRole("heading", { name: "Compare recommendations" }),
  ).toBeVisible();
  const picker = page.getByLabel("Comparison JSON");
  const load = (contents: string) =>
    picker.setInputFiles({
      name: "orders.json",
      mimeType: "application/json",
      buffer: Buffer.from(contents),
    });
  const receipt = exampleComparison();
  await load(JSON.stringify(receipt));
  await expect(page.getByRole("heading", { name: receipt.case })).toBeFocused();
  await expect(page.getByText("Draft labels", { exact: true })).toBeVisible();
  const rows = page.locator(".comparison-row");
  await expect(rows).toHaveCount(3);
  await rows.first().locator(":scope > summary").press("Enter");
  await expect(rows.first()).toContainText("No recommendation");
  await rows.first().getByText("Source locations").press("Enter");
  await rows
    .first()
    .locator(".revision-evidence summary")
    .last()
    .press("Enter");
  const location = rows.first().locator(".revision-evidence[open] p");
  await expect(location).toBeVisible();
  await expect(location).toContainText("Calls discount");
  await rows.first().getByText("Head operations").press("Enter");
  await expect(
    rows.first().getByText("orders.py:3–4", { exact: true }),
  ).toBeVisible();
  await expect(rows.first()).toContainText("Resolved call path");
  await noOverflow(page);
  await page.getByLabel("Show tests").selectOption("missed");
  await expect(rows).toHaveCount(1);
  await expect(page.getByRole("status")).toHaveText("1 test");
  await expect(rows.first()).toContainText("test_late");
  await page.getByRole("searchbox").fill("unknown test");
  await expect(page.getByText("No tests match these filters.")).toBeVisible();
  await page.getByRole("button", { name: "Clear filters" }).press("Enter");
  await expect(rows).toHaveCount(3);
  await load(JSON.stringify({ ...receipt, review: "confirmed" }));
  await expect(page.getByRole("alert")).toContainText("draft");
  await expect(rows).toHaveCount(3);
  await load(" ".repeat(8 * 1024 * 1024 + 1));
  await expect(page.getByRole("alert")).toContainText("8 MiB");
  await load("{");
  await expect(page.getByRole("alert")).toContainText("JSON");
  await expect(rows).toHaveCount(3);
  await load(JSON.stringify(receipt));
  await expect(page.getByRole("alert")).toHaveCount(0);
  await page.getByLabel("Show tests").selectOption("exits");
  await expect(rows.first()).toContainText("Displaced");
  receipt.rows[1].candidate = receipt.rows[2].candidate;
  await load(JSON.stringify(receipt));
  await expect(rows.nth(1)).toContainText("No longer recommended");
  await page.getByLabel("Show tests").selectOption("exits");
  await expect(rows.first()).toContainText("No longer recommended");
  await noOverflow(page);
  expect(requests).toEqual([]);
});

test("offline comparison pages long lists, preserves literal text and resets on search", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 844 });
  await page.goto("/?compare");
  const receipt = exampleComparison();
  receipt.case = "<em>discount</em>";
  const extra = Array.from({ length: 24 }, (_, i) => ({
    ...receipt.rows[2],
    test: "test_long.py::test_" + "x".repeat(120) + i,
    label: "unclassified",
  }));
  receipt.rows.push(...extra);
  await page.getByLabel("Comparison JSON").setInputFiles({
    name: "large.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify(receipt)),
  });
  await expect(page.getByRole("heading", { name: receipt.case })).toBeFocused();
  await expect(page.locator(".comparison em")).toHaveCount(0);
  const rows = page.locator(".comparison-row");
  await expect(rows).toHaveCount(25);
  await page.getByRole("button", { name: "Next" }).press("Enter");
  await expect(page.getByRole("status")).toContainText("26–27 of 27");
  await expect(page.locator(".comparison-list h3")).toBeFocused();
  await expect(rows).toHaveCount(2);
  await noOverflow(page);
  await page.getByRole("searchbox").fill("test_orders");
  await expect(rows).toHaveCount(3);
  await expect(page.getByRole("button", { name: "Next" })).toHaveCount(0);
  await page.getByLabel("Show tests").selectOption("changed");
  await expect(rows).toHaveCount(2);
  await noOverflow(page);
});

test("report activation respects a focus move immediately after the explorer receives focus", async ({
  page,
}) => {
  await page.addInitScript(() => {
    // Move focus exactly once, at the first opportunity after report activation.
    function move(event: FocusEvent) {
      if (
        !(event.target instanceof Element) ||
        !event.target.matches('[aria-label="Change explorer"]')
      )
        return;
      document.removeEventListener("focusin", move);
      document.querySelector<HTMLAnchorElement>(".skip-link")!.focus();
    }
    document.addEventListener("focusin", move);
  });
  await manyTests(page);
  await expect(
    page.getByRole("link", { name: "Skip to workspace" }),
  ).toBeFocused();
});
