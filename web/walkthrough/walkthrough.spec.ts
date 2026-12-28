import { readFile, writeFile } from "node:fs/promises";
import { test, expect, type Page } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { cases, chooseCase } from "./catalog";

const example = (page: Page, name: string) =>
  page
    .getByRole("navigation", { name: "Examples" })
    .getByRole("link", { name });
const selected = (page: Page) => page.locator(".test-row.selected");
const button = (page: Page, name: string) =>
  page.getByRole("button", { name, exact: true });
const checkWidth = async (page: Page) =>
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);

let errors: string[];
test.beforeEach(async ({ page, baseURL }) => {
  errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  await page.route("**/*", (route) => {
    const request = route.request();
    const url = new URL(request.url());
    if (
      request.method() === "GET" &&
      url.origin === new URL(baseURL!).origin &&
      /^\/CodeImpact\/(?:assets\/[\w-]+\.(?:css|js|svg)|(?:checkout|feed|lookup)\.json|NOTICE\.txt)?$/.test(
        url.pathname,
      )
    )
      return route.continue();
    errors.push(request.url());
    return route.abort();
  });
});
test.afterEach(() => expect(errors).toEqual([]));

test("unchanged checkout test keeps its rank, evidence, code and map", async ({
  page,
  browserName,
}) => {
  await page.goto("./");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    cases[0].question,
  );
  await expect(page.locator(".nav-context")).toHaveText("Recorded analysis");
  await expect(
    page.locator('input[type="file"],input[type="password"],a[href="/docs"]'),
  ).toHaveCount(0);
  await expect(page.getByText("New analysis")).toHaveCount(0);
  await expect(page.locator(".guide-note")).toContainText("test_health");
  await expect(selected(page)).toHaveAttribute("data-symbol", cases[0].test);
  await expect(selected(page).locator(".test-order")).toContainText("03");
  await expect(page.locator(".guide-path")).toContainText("Rank 3");
  await expect(page.locator(".guide-path ol button")).toHaveText([
    "test_create_order",
    "create_order",
    "checkout",
    "discount",
  ]);
  await page.keyboard.press(browserName === "webkit" ? "Alt+Tab" : "Tab");
  await expect(
    page.getByRole("link", { name: "Skip to workspace" }),
  ).toBeFocused();
  expect(
    await page.evaluate(
      () => getComputedStyle(document.activeElement!).outlineStyle,
    ),
  ).not.toBe("none");
  await button(page, "test_create_order").press("Enter");
  const inspector = page.getByRole("complementary", {
    name: "Evidence inspector",
  });
  await expect(
    inspector.getByRole("heading", { name: "Evidence", exact: true }),
  ).toBeFocused();
  await expect(inspector).toContainText("Path exists in both revisions");
  await expect(inspector.locator(".evidence-path li")).toHaveCount(4);
  await button(page, "Open changed code").press("Enter");
  await expect(
    page.getByRole("region", { name: "Before source" }),
  ).toContainText("return total * 0.10");
  await expect(
    page.getByRole("region", { name: "After source" }),
  ).toContainText("return total * 0.15");
  await checkWidth(page);
  await button(page, "Back to test").click();
  await expect(selected(page)).toBeFocused();
  await selected(page).press("Enter");
  await button(page, "Focus path in Map").press("Enter");
  await expect(
    page.getByLabel("Jump to path symbol").locator("option:enabled"),
  ).toHaveText([
    "1. tests/test_api.py::test_create_order",
    "2. shop/api.py::create_order",
    "3. shop/cart.py::checkout",
    "4. shop/pricing.py::discount",
  ]);
  await expect(page.locator(".react-flow__node")).toHaveCount(4);
  await checkWidth(page);
});

test("plans and selection stay with their recording across navigation", async ({
  page,
}) => {
  await page.goto("./?case=checkout");
  await button(page, "Review plan").click();
  const dialog = page.getByRole("dialog");
  await dialog.getByRole("button", { name: /test_create_order/ }).click();
  await button(page, "Flag follow-up").click();
  await expect(dialog).toContainText("1 follow-up");
  const pending = page.waitForEvent("download");
  await button(page, "Download Markdown").click();
  const markdown = await readFile(await (await pending).path(), "utf8");
  expect(markdown).toContain("## Follow-up (1)");
  expect(markdown).toContain(cases[0].test);
  expect(markdown).toContain("full test suite");
  expect(markdown).not.toContain("def discount");
  await page.keyboard.press("Escape");
  await example(page, "RSS filter").press("Enter");
  await expect(page).toHaveURL(/\?case=feed$/);
  await expect(page.locator(".test-row")).toHaveCount(10);
  await expect(page.locator(".test-row").first()).toContainText(
    "test_entry_without_link",
  );
  await expect(page.locator(".test-row").first()).toContainText(
    "Test itself changed",
  );
  await expect(selected(page)).toHaveAttribute("data-symbol", cases[1].test);
  await expect(selected(page).locator(".test-order")).toContainText("02");
  await expect(page.locator(".guide-path")).toContainText("filter_feed");
  await expect(page.locator(".guide-code")).toContainText("if entry_link");
  await expect(page.locator(".plan-status")).toHaveCount(0);
  await expect(page.getByText(/test_health/)).toHaveCount(0);
  await page.reload();
  await expect(selected(page)).toHaveAttribute("data-symbol", cases[1].test);
  await expect(page.getByRole("link", { name: /MIT notice/ })).toHaveAttribute(
    "href",
    "./NOTICE.txt",
  );
  await page.getByLabel("Search tests").fill("no_such_test");
  await expect(page.getByText("No matching tests")).toBeVisible();
  await checkWidth(page);
  await page.goBack();
  await expect(selected(page)).toHaveAttribute("data-symbol", cases[0].test);
  await expect(selected(page).locator(".plan-status")).toHaveText("Follow-up");
  await expect(page.getByLabel("Search tests")).toHaveValue("");
});

test("a real static limit is distinct from filtering or discovery failure", async ({
  page,
}) => {
  await page.goto("./?case=lookup");
  await expect(page.locator(".guide-path")).toContainText("Discovered 1");
  await expect(page.locator(".guide")).toContainText("getattr");
  await expect(
    page.getByRole("heading", { name: "No tests recommended" }),
  ).toBeVisible();
  await expect(
    page.getByText("No tests discovered", { exact: true }),
  ).toHaveCount(0);
  await expect(page.locator(".test-row")).toHaveCount(0);
  await expect(page.locator(".guide-note")).toContainText("Run the full suite");
  await button(page, "Review changed code").click();
  await expect(page.locator(".change-row.selected")).toContainText("standard");
  await expect(
    page.getByRole("region", { name: "After source" }),
  ).toContainText("0.08");
  await checkWidth(page);
});

test("only catalog IDs can select recordings", async ({ page }) => {
  for (const query of [
    "?case=__proto__",
    "?case=feed&case=checkout",
    "?case=",
    "?case=%FF",
    "?case=../../private",
    "?case=constructor",
  ]) {
    expect(chooseCase(query)).toEqual({ example: cases[0], unknown: true });
  }
  await page.goto("./?case=https%3A%2F%2Fexample.org&compare#//example.org");
  await expect(
    page.getByRole("status").filter({ hasText: "Unknown example" }),
  ).toBeVisible();
  await expect(selected(page)).toHaveAttribute("data-symbol", cases[0].test);
  await example(page, "Static limit").click();
  await expect(page.locator(".guide-path")).toContainText("No supported path");
  await expect(page.getByText(/Unknown example/)).toHaveCount(0);
});

test("invalid evidence and structurally valid substitutions fail closed", async ({
  page,
}) => {
  for (const change of ["edge", "label"]) {
    await page.route("**/checkout.json", async (route) => {
      const response = await route.fetch();
      const json = await response.json();
      if (change === "edge") json.recommendations[2].evidence_edges.reverse();
      else json.label = "Altered recording";
      await route.fulfill({ response, json });
    });
    await page.goto("./");
    await expect(page.getByRole("alert")).toContainText(
      "Recording unavailable",
    );
    await expect(page.locator(".test-row")).toHaveCount(0);
    await expect(button(page, "Review plan")).toHaveCount(0);
    await page.unroute("**/checkout.json");
  }
  await example(page, "RSS filter").click();
  await expect(selected(page)).toHaveAttribute("data-symbol", cases[1].test);
});

test("sharing keeps just the fixed case and the original recorded report", async ({
  page,
  baseURL,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", { value: undefined });
  });
  await page.goto("./?source=unused&case=feed#unused");
  await button(page, "Copy example link").click();
  const manual = page.getByLabel("Copy example link manually");
  await expect(manual).toBeFocused();
  await expect(manual).toHaveValue(baseURL + "?case=feed");
  await checkWidth(page);
  await button(page, "Map this path").click();
  await expect(page.locator(".react-flow__node")).toHaveCount(2);
  await expect(page.locator(".focused-path-label")).toContainText(
    "UtilsTest.test_filter_categories",
  );
  await checkWidth(page);
  const download = page.waitForEvent("download");
  await page.getByRole("link", { name: /Export report/ }).click();
  const saved = await readFile(await (await download).path());
  const recording = await readFile(
    new URL("../demo-dist/CodeImpact/feed.json", import.meta.url),
  );
  expect(saved.equals(recording)).toBe(true);
});

for (const item of cases) {
  test(`${item.id} stays readable in both themes`, async ({ page }, info) => {
    await page.goto("./?case=" + item.id);
    await expect(page.locator(".guide")).toBeVisible();
    for (const theme of ["light", "dark"]) {
      if (theme === "dark") await button(page, "Switch to dark theme").click();
      await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
      await checkWidth(page);
      await page.screenshot({
        path: info.outputPath(theme + ".png"),
        fullPage: true,
        scale: "css",
      });
      const scan = await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
        .analyze();
      if (scan.incomplete.length) {
        const pending = scan.incomplete.map(({ id, nodes }) => [
          id,
          nodes.length,
        ]);
        console.log(
          info.project.name,
          item.id,
          theme,
          "manual checks",
          pending,
        );
        await writeFile(
          info.outputPath(theme + "-manual.json"),
          JSON.stringify(scan.incomplete, null, 2),
        );
      }
      expect(scan.violations).toEqual([]);
    }
  });
}
