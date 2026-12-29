import { test, expect, type Page } from "@playwright/test";
import example from "../src/atlas-example.json" with { type: "json" };

const rows = (page: Page) => page.locator(".atlas-row");
const inspect = (page: Page) =>
  page.getByRole("region", { name: "Test investigation" });
async function demo(page: Page) {
  await page.goto("/?compare");
  await page.getByRole("button", { name: "Investigate rates" }).press("Enter");
  await expect(
    page.getByRole("heading", { name: "example/courier" }),
  ).toBeFocused();
}
async function fits(page: Page) {
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth - window.innerWidth,
    ),
  ).toBeLessThanOrEqual(1);
}

test("conditional timeline, byte sites and browser back keep the review context", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (request) => {
    if (request.method() !== "GET" || request.url().includes("/api/"))
      requests.push(request.url());
  });
  await demo(page);
  await expect(page.locator("main")).toContainText("Authored illustration");
  await page.getByLabel("Show tests").selectOption("clearer");
  await expect(rows(page)).toHaveCount(1);
  const trigger = rows(page).first();
  await trigger.press("Enter");
  const panel = inspect(page);
  await expect(panel).toContainText("pytest 7.4.4");
  await expect(panel).toContainText("Conditional");
  await panel.getByRole("button", { name: "Base", exact: true }).click();
  const step = panel.getByRole("button", { name: /Changed expression/ });
  await step.press("Enter");
  const modal = page.getByRole("dialog");
  await expect(modal).toContainText("Base revision");
  await expect(modal.locator("pre")).toContainText("return 12");
  await expect(modal.locator("mark")).toHaveText("12");
  await page.goBack();
  await expect(modal).toHaveCount(0);
  await expect(step).toBeFocused();
  await panel.getByRole("button", { name: "Head", exact: true }).click();
  await step.press("Enter");
  await expect(modal.locator("pre")).toContainText("return 18");
  await expect(modal.locator("mark")).toHaveText("18");
  await page.keyboard.press("Escape");
  await expect(step).toBeFocused();
  await expect(page.getByLabel("Show tests")).toHaveValue("clearer");
  expect(requests).toEqual([]);
});

test("cutoffs keep complete orders, separate bypasses, missed and conservative paths", async ({
  page,
}) => {
  await demo(page);
  const filter = page.getByLabel("Show tests");
  for (const [key, n] of Object.entries({
    all: 7,
    unknown: 2,
    uncertain: 1,
    added: 1,
    removed: 1,
    conditional: 1,
    missed: 1,
    noisy: 1,
    stronger: 1,
    weaker: 0,
  })) {
    await filter.selectOption(key);
    await expect(rows(page)).toHaveCount(n);
  }
  await expect(page.getByText("No tests match these filters.")).toBeVisible();
  await filter.selectOption("displaced");
  await page.getByRole("button", { name: "Top 1", exact: true }).click();
  await expect(rows(page)).toHaveCount(1);
  await expect(rows(page)).toContainText("test_configured_service");
  await page.getByRole("button", { name: "All ranks" }).click();
  await filter.selectOption("unknown");
  await expect(rows(page).last()).toContainText("No pick");
  await filter.selectOption("removed");
  await expect(page.locator(".atlas-queue [role=status]")).toHaveText("1 test");
  await rows(page).first().click();
  await expect(inspect(page)).toContainText("Bypassed expression");
  await inspect(page).getByText("Compare engine records").click();
  await expect(inspect(page)).toContainText("Withheld evidence");
  const ranges = inspect(page).locator(
    ".comparison-proof.candidate .comparison-location",
  );
  await expect(ranges).toContainText("courier/rates.py:1–8");
  await expect(ranges).not.toContainText("courier/rates.py:1–4");
  await filter.selectOption("missed");
  await rows(page).first().click();
  await expect(inspect(page)).toContainText("Dynamic fixture lookup");
  await expect(inspect(page)).toContainText("pricing fixture");
  await expect(inspect(page).locator("ol")).toHaveCount(0);
});

test("file rejection preserves search and selection, keyboard moves between full IDs", async ({
  page,
}) => {
  await page.goto("/?compare");
  const open = (data: unknown) =>
    page.getByLabel("Comparison JSON").setInputFiles({
      name: "rates.json",
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(data)),
    });
  await open(example);
  await page.getByRole("searchbox", { name: "Search tests" }).fill("express");
  await expect(rows(page)).toHaveCount(2);
  await rows(page).first().press("ArrowDown");
  await expect(rows(page).last()).toBeFocused();
  await rows(page).last().press("Enter");
  await open({
    ...example,
    study: { ...example.study, repository: "changed" },
  });
  await expect(page.getByRole("alert")).toContainText(
    "Still showing rates.json",
  );
  await expect(inspect(page)).toContainText("test_express_invoice");
  await expect(page.getByRole("searchbox")).toHaveValue("express");
});

test("review stays readable on phones, tablets and wide displays", async ({
  page,
}, testInfo) => {
  const widths =
    testInfo.project.name === "desktop"
      ? [320, 375, 390, 768, 1024, 1280, 1440, 1920]
      : [page.viewportSize()!.width];
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const colorScheme of ["light", "dark"] as const) {
    await page.emulateMedia({ colorScheme });
    await demo(page);
    for (const width of widths) {
      await page.setViewportSize({ width, height: 840 });
      await fits(page);
      await rows(page).first().click();
      await expect(inspect(page)).toBeVisible();
      await fits(page);
      const request = inspect(page).getByRole("button", {
        name: /Fixture request/,
      });
      await request.click();
      const dialog = page.getByRole("dialog");
      await expect(dialog).toBeVisible();
      await fits(page);
      await page.keyboard.press("Escape");
      // History navigation closes the dialog asynchronously. The next
      // Escape belongs to the investigation after focus returns.
      await expect(dialog).toHaveCount(0);
      await expect(request).toBeFocused();
      if (width < 900) {
        await page.keyboard.press("Escape");
        await expect(rows(page).first()).toBeFocused();
      }
    }
  }
});

test("the shipped inspector identifies phases and review limits without evaluation labels", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Load demo", exact: true }).click();
  await page.locator(".test-row").last().waitFor();
  await expect(page.locator(".review-assumptions")).toHaveCount(0);
  await page.getByRole("button", { name: "Trace view" }).click();
  await page.locator(".test-row").last().click();
  const button = page.getByRole("button", {
    name: "View evidence",
    exact: true,
  });
  if (await button.isVisible()) await button.click();
  const inspector = page.getByRole("complementary", {
    name: "Evidence inspector",
  });
  await inspector.getByText("Review assumptions", { exact: true }).click();
  await expect(inspector).toContainText("3 call links");
  await expect(inspector).toContainText("branch conditions");
  await expect(inspector).not.toContainText("Draft source judgment");
});

test("Escape returns to the displayed row after automatic selection, filtering or a budget reset", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await demo(page);
  const first = rows(page).first(),
    last = rows(page).last();
  const escape = async () => {
    await inspect(page)
      .getByRole("button", { name: "Head", exact: true })
      .press("Escape");
    await expect(first).toHaveAttribute("aria-current", "true");
    await expect(first).toBeFocused();
  };
  await escape();
  await first.press("ArrowUp");
  await expect(first).toBeFocused();
  await first.press("End");
  await expect(last).toBeFocused();
  await last.press("ArrowDown");
  await expect(last).toBeFocused();
  await last.press("Home");
  await expect(first).toBeFocused();

  await last.press("Enter");
  await page.getByLabel("Show tests").selectOption("removed");
  await expect(first).toContainText("test_standard_rate");
  await escape();

  await page.getByLabel("Show tests").selectOption("all");
  await rows(page).nth(1).press("Enter");
  await page.getByRole("button", { name: "Top 1", exact: true }).click();
  await expect(first).toContainText("test_express_rate");
  await escape();
});
