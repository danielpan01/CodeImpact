import { test, expect } from "@playwright/test";
import { semanticExample } from "./semantic-example";

test("review a 10,000-test comparison at the byte and path limits", async ({
  page,
}, info) => {
  const data = semanticExample(10_000, 128, 4_000);
  data.case = "checkout_scale";
  data.repository = "fixture/checkout";
  const json = Buffer.from(JSON.stringify(data));
  const bytes = Buffer.alloc(8 * 1024 * 1024, " ");
  expect(json.length).toBeLessThanOrEqual(bytes.length);
  json.copy(bytes);
  await page.goto("/?compare");
  const input = page.getByLabel("Comparison JSON");
  const rows = page.locator(".comparison-row");
  const proof = page.locator(".comparison-proof");
  const status = page.getByRole("status");
  const search = page.getByRole("searchbox");
  const load = (buffer: Buffer) =>
    input.setInputFiles({
      name: "scale.json",
      mimeType: "application/json",
      buffer,
    });
  await input.waitFor({ state: "attached" });
  const start = performance.now();
  await load(bytes);
  await expect(status).toContainText("1–25 of 10000", { timeout: 15_000 });
  const loaded = performance.now();
  expect(
    await page
      .locator(".comparison-stats dd")
      .evaluateAll((items) =>
        items.every(
          (item) =>
            item.clientHeight <=
            parseFloat(getComputedStyle(item).fontSize) * 1.5,
        ),
      ),
  ).toBe(true);
  await expect(rows).toHaveCount(25);
  await expect(proof).toHaveCount(0);
  await rows.first().locator("summary").press("Enter");
  await expect(proof).toHaveCount(2);
  await expect(proof.locator("li")).toHaveCount(128);
  await page.getByText("Source locations").press("Enter");
  const last = proof.locator(".revision-evidence summary").last();
  await expect(proof.locator(".revision-evidence p")).toHaveCount(0);
  await last.press("Enter");
  await expect(proof.locator(".revision-evidence[open] p")).toBeVisible();
  await expect(last).toBeInViewport();
  await last.press("Escape");
  await expect(rows.first().locator("summary")).toBeFocused();
  const find = performance.now();
  await search.fill("test_line_9999");
  await expect(status).toHaveText("1 test");
  const found = performance.now();
  await expect(rows.first()).toContainText("test_line_9999");
  await search.fill("");
  await page.getByRole("button", { name: "Top 5", exact: true }).click();
  await expect(rows).toHaveCount(25);
  const move = performance.now();
  await page.getByRole("button", { name: "Next", exact: true }).click();
  await expect(status).toContainText("26–50 of 10000");
  const moved = performance.now();
  await load(Buffer.from([255, 254, 255]));
  await expect(page.getByRole("alert")).toContainText("UTF-8");
  await expect(status).toContainText("26–50 of 10000");
  await expect(
    page.getByRole("button", { name: "Top 5", exact: true }),
  ).toHaveAttribute("aria-pressed", "true");
  console.log(info.project.name, {
    jsonBytes: json.length,
    totalBytes: bytes.length,
    importMs: Math.round(loaded - start),
    searchMs: Math.round(found - find),
    nextMs: Math.round(moved - move),
  });
});
