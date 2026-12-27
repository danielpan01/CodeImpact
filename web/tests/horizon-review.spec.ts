import { test, expect, type Page } from "@playwright/test";
import { readFile } from "node:fs/promises";
import { loadDemo, showEvidence } from "./helpers";

const choose = (page: Page, name: string) =>
  page.getByRole("button", { name, exact: true });
const saved = "tests/quality/fixtures/demo.json";

test("an open discovery explanation cannot hide the review action behind navigation", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await page
    .getByLabel("Saved report JSON")
    .setInputFiles("tests/quality/fixtures/unsupported-discovery.json");
  await page.locator(".discovery-scope summary").click();
  await page.locator(".discovery-scope p").last().scrollIntoViewIfNeeded();
  // The empty queue is short. Keep both the action and the discovery text
  // accessible without an overlapping sticky bar.
  const nav = await page.locator(".workspace-nav").boundingBox();
  const action = await choose(page, "Review changed code").boundingBox();
  expect(nav!.y + nav!.height).toBeLessThanOrEqual(action!.y);
  await choose(page, "Review changed code").click();
  await expect(
    page.getByRole("heading", { name: "Changed code" }),
  ).toBeVisible();
});

test("a damaged UTF-8 label cannot silently replace the active review", async ({
  page,
}) => {
  await loadDemo(page);
  await choose(page, "New analysis").click();
  const data = await readFile(saved);
  const offset = data.indexOf("Checkout service");
  expect(offset).toBeGreaterThan(0);
  data[offset] = 0xff;
  await page.getByLabel("Saved report JSON").setInputFiles({
    name: "damaged.json",
    mimeType: "application/json",
    buffer: data,
  });
  await expect(page.getByRole("alert")).toContainText("UTF-8");
  await expect(choose(page, "Open saved report")).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(page.locator(".analysis-label")).toContainText(
    "Checkout service",
  );
  await expect(page.locator(".saved-file-context")).toHaveCount(0);
});

test("a rejected snapshot preserves a saved report, selection and review progress", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByLabel("Saved report JSON").setInputFiles(saved);
  await choose(page, "Review plan").click();
  await choose(page, "Flag follow-up").click();
  await page.keyboard.press("Escape");
  await page.locator(".test-row").last().click();
  await choose(page, "New analysis").click();
  await page.getByLabel("Upload snapshot JSON").setInputFiles({
    name: "incomplete.json",
    mimeType: "application/json",
    buffer: Buffer.from("{}"),
  });
  await expect(page.getByRole("alert")).toBeFocused();
  await expect(page.getByRole("alert")).toContainText("previous report");
  await expect(choose(page, "Export report")).toBeDisabled();
  await choose(page, "Close analysis input").click();
  await expect(choose(page, "Export report")).toBeEnabled();
  await expect(page.locator(".saved-file-context")).toContainText("demo.json");
  await expect(page.locator(".test-row").last()).toHaveClass(/selected/);
  await choose(page, "Review plan").click();
  await expect(page.getByRole("dialog")).toContainText("1 follow-up");
});

test("copy feedback expires when the review plan changes", async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { async writeText() {} },
    });
  });
  await loadDemo(page);
  await choose(page, "Review plan").click();
  const copied = page.getByText("Copied", { exact: true });
  await choose(page, "Copy Markdown").click();
  await expect(copied).toBeVisible();
  await choose(page, "Flag follow-up").click();
  await expect(copied).toHaveCount(0);
});

test("review scope uses path endpoints, status and rank before filtering", async ({
  page,
}) => {
  await loadDemo(page);
  await expect(
    page.getByRole("region", { name: "Analysis summary" }),
  ).toContainText("4 discovered");
  await choose(page, "Review plan").click();
  await choose(page, "Flag follow-up").click();
  await expect(page.getByRole("dialog")).toContainText("1 follow-up");
  await page.keyboard.press("Escape");
  await choose(page, "Refine tests").click();
  await page
    .getByRole("combobox", { name: "Changed file", exact: true })
    .selectOption("shop/pricing.py");
  await page.getByLabel("Search dependency").fill("checkout");
  await page.getByLabel("Group results").selectOption("target");
  await choose(page, "Apply filters").click();
  await expect(page.locator(".test-row")).toHaveCount(2);
  await expect(page.locator(".test-order").first()).toContainText("02");
  await expect(
    page.getByRole("heading", { name: "shop/pricing.py::discount" }),
  ).toBeVisible();
  await page.getByLabel("Review limit").selectOption("1");
  await expect(page.locator(".test-row")).toHaveCount(0);
  await choose(page, "Show selected test").click();
  await choose(page, "Refine tests").click();
  await page.getByLabel("Plan status").selectOption("followUp");
  await page.getByLabel("Group results").selectOption("file");
  await choose(page, "Apply filters").click();
  await expect(page.locator(".test-row")).toHaveCount(1);
  await expect(page.locator(".test-row")).toContainText("test_discount");
  await expect(page.locator(".test-row")).toContainText("Follow-up");
  await expect(
    page.getByRole("heading", { name: "tests/test_pricing.py" }),
  ).toBeVisible();
  await choose(page, "Refine tests").click();
  const loaded = page.waitForEvent("download");
  await choose(page, "Download manifest").click();
  const download = await loaded;
  const manifest = JSON.parse(await readFile(await download.path(), "utf8"));
  expect(manifest.schema).toBe("codeimpact-review-selection-v1");
  expect(manifest.tests).toEqual([
    {
      rank: 1,
      symbol: "tests/test_pricing.py::test_discount",
      status: "followUp",
    },
  ]);
  expect(manifest.full_suite_required).toBe(true);
  expect(JSON.stringify(manifest)).not.toContain("def ");
  await page.keyboard.press("Escape");
  await expect(choose(page, "Refine tests")).toBeFocused();
});
test("checklist is based on the inspected test and reviewing remains explicit", async ({
  page,
}) => {
  await loadDemo(page);
  await choose(page, "Review plan").click();
  const plan = page.getByRole("dialog");
  await plan.getByRole("button", { name: /test_create_order/ }).click();
  await plan.getByText("Review checklist", { exact: true }).click();
  await expect(plan).toContainText("shop/pricing.py::discount");
  await expect(plan).toContainText("3 call edges");
  await plan.getByRole("checkbox").first().check();
  await expect(plan).toContainText("0 of 3 reviewed");
  await expect(choose(page, "Copy Markdown")).toBeVisible();
  await choose(page, "Open full evidence").click();
  await showEvidence(page);
  await page.getByText("Copy references", { exact: true }).click();
  await expect(choose(page, "Copy test ID")).toBeVisible();
  await expect(choose(page, "Copy path")).toBeVisible();
  await expect(choose(page, "Copy locations")).toBeVisible();
  await choose(page, "Focus path in Map").click();
  await page.getByText("Path details", { exact: true }).click();
  await expect(
    page
      .getByRole("list", { name: "Directed dependencies" })
      .getByRole("listitem"),
  ).toHaveCount(3);
});
test("a denied clipboard leaves evidence and Markdown available for manual copying", async ({
  page,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: {
        async writeText() {
          throw new Error("Permission denied");
        },
      },
    });
  });
  await loadDemo(page);
  await showEvidence(page);
  await page.locator(".copy-references summary").click();
  await choose(page, "Copy path").click();
  const path = page.getByRole("textbox", { name: "Copy path manually" });
  await expect(path).toBeFocused();
  await expect(path).toHaveValue(/test_discount → shop\/pricing\.py::discount/);
  await choose(page, "Review plan").click();
  await choose(page, "Copy Markdown").click();
  const fallback = page.getByRole("textbox", {
    name: "Copy Markdown manually",
  });
  await expect(fallback).toBeFocused();
  await expect(fallback).toHaveValue(/^# CodeImpact review plan/);
  await expect(fallback).toHaveAttribute("readonly", "");
  await page.keyboard.press("Escape");
  await expect(choose(page, "Review plan")).toBeFocused();
});

test("a dropped report stays local and the drop zone rejects ambiguous selections", async ({
  page,
}) => {
  const requests: string[] = [];
  page.on("request", (r) => {
    if (r.method() !== "GET") requests.push(r.url());
  });
  await page.goto("/");
  const body = await readFile(saved, "utf8");
  const drop = (count: number) =>
    page.locator(".saved-report-entry").evaluate(
      (el, payload) => {
        const data = new DataTransfer();
        for (let i = 0; i < payload.count; i++)
          data.items.add(new File([payload.body], "review-" + i + ".json"));
        el.dispatchEvent(
          new DragEvent("drop", {
            dataTransfer: data,
            bubbles: true,
            cancelable: true,
          }),
        );
      },
      { count, body },
    );
  await drop(2);
  await expect(page.getByRole("alert")).toContainText("Drop one report");
  await expect(page.locator(".test-row")).toHaveCount(0);
  await drop(1);
  await expect(page.locator(".test-row")).toHaveCount(3);
  await expect(page.locator(".saved-file-context")).toContainText(
    "review-0.json",
  );
  expect(requests).toEqual([]);
});

test("invalid encoding fails before sending a snapshot and a valid review can resume", async ({
  page,
}) => {
  let uploads = 0;
  await page.route("**/api/analyze", async (route) => {
    uploads++;
    await route.abort();
  });
  await page.goto("/");
  await choose(page, "Use example URL").click();
  await expect(page.locator("#pr-url")).toHaveValue(
    "https://github.com/pallets/markupsafe/pull/469",
  );
  await page.getByLabel("Saved report JSON").setInputFiles(saved);
  await choose(page, "New analysis").click();
  await page.getByLabel("Upload snapshot JSON").setInputFiles({
    name: "bad.json",
    mimeType: "application/json",
    buffer: Buffer.from([34, 255, 34]),
  });
  await expect(page.getByRole("alert")).toContainText("UTF-8");
  expect(uploads).toBe(0);
  await expect(page.getByRole("button", { name: "Retry demo" })).toHaveCount(0);
  await choose(page, "Close analysis input").click();
  await expect(page.getByRole("alert")).toHaveCount(0);
  await expect(page.locator(".test-row")).toHaveCount(3);
});
test("empty recommendations explain the evidence boundary without promising safety", async ({
  page,
}) => {
  await page.goto("/");
  const head = {
    files: {
      "a.py": "def rate(): return 2\n",
      "test_b.py": "def test_calendar(): pass\n",
    },
  };
  const base = { files: { ...head.files, "a.py": "def rate(): return 1\n" } };
  await page.getByLabel("Upload snapshot JSON").setInputFiles({
    name: "separate.json",
    mimeType: "application/json",
    buffer: Buffer.from(JSON.stringify({ base, head })),
  });
  const empty = page.getByRole("region", { name: "Coverage gaps" });
  await expect(empty).toContainText("No supported path");
  await expect(empty).toContainText("1 discovered");
  await expect(empty).toContainText("1 changed");
  await expect(
    page.getByRole("region", { name: "Analysis summary" }),
  ).toContainText("Manual review");
  await expect(page.locator(".test-row")).toHaveCount(0);
  await choose(page, "Review changed code").click();
  await expect(
    page.getByRole("region", { name: "After source" }),
  ).toBeVisible();
});
test("keyboard navigation and scope expansion work at compact and wide widths", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await loadDemo(page);
  await page.locator(".test-row").first().press("ArrowDown");
  await expect(page.locator(".test-row").nth(1)).toBeFocused();
  for (const width of [320, 360, 375, 390, 430, 768, 1024, 1280, 1440, 1920]) {
    await page.setViewportSize({ width, height: 880 });
    await choose(page, "Refine tests").click();
    await expect(page.getByRole("dialog")).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBe(true);
    await page.keyboard.press("Escape");
    await expect(choose(page, "Refine tests")).toBeFocused();
  }
  // Simulate enlarged text independently of browser display scaling.
  await page.setViewportSize({ width: 390, height: 780 });
  await page.addStyleTag({
    content:
      ".refine-dialog :is(label, button, p, strong) { font-size: 24px; }",
  });
  await choose(page, "Refine tests").click();
  const dialog = page.getByRole("dialog");
  expect(await dialog.evaluate((d) => d.scrollWidth <= d.clientWidth)).toBe(
    true,
  );
  await choose(page, "Apply filters").press("Enter");
  await expect(choose(page, "Refine tests")).toBeFocused();
});

test("empty experiment links head questions to missed tests without assigning ranks", async ({
  page,
}) => {
  await page.goto("/?compare");
  await choose(page, "Investigate misses").click();
  await page.getByLabel("Show tests").selectOption("missed");
  const region = page.getByRole("complementary", { name: "Review assistance" });
  await region.locator("summary").click();
  await expect(region.locator("li")).toHaveCount(2);
  await expect(region).toContainText("mimicbot/cli.py");
  await region.getByRole("button", { name: /Open test.*standard/ }).click();
  const detail = page.locator(".atlas-detail");
  await expect(detail.locator("h3")).toBeFocused();
  await expect(detail).toContainText("test_standard_preprocess");
  await expect(detail).toContainText("Unresolved prerequisite");
  await expect(detail).toContainText("Atlas — → Horizon —");
  await expect(detail.locator(".atlas-terminal")).toHaveCount(0);
  await page.keyboard.press("Escape");
  await expect(page.locator(".atlas-row[aria-current]")).toBeFocused();
  await expect(page.getByLabel("Show tests")).toHaveValue("missed");
  await page.getByLabel("Show tests").selectOption("selected");
  await expect(page.locator(".atlas-row")).toHaveCount(0);
  await region
    .getByRole("button", { name: /Clear filters and open.*standard/ })
    .click();
  await expect(detail.locator("h3")).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(page.getByLabel("Show tests")).toHaveValue("all");
});

test("the collision demo shows the rejected exclusion without claiming execution", async ({
  page,
}) => {
  await page.goto("/?compare");
  const open = choose(page, "Inspect collision");
  await open.click();
  const panel = page.getByRole("dialog", {
    name: "When an import replaces a function",
  });
  await expect(panel).toContainText("Atlas removed this test");
  await expect(panel).toContainText("Horizon keeps the fallback");
  await expect(panel).toContainText("market/compute.py::apps");
  await expect(panel).toContainText("tests/test_volume.py::Parcel.test_many");
  await panel.getByRole("button", { name: "Base", exact: true }).click();
  await expect(panel).toContainText("return 11");
  await panel.getByRole("button", { name: "Head", exact: true }).click();
  await expect(panel).toContainText("return 18");
  await page.keyboard.press("Escape");
  await expect(open).toBeFocused();
});

test("narrow URL entry is a single line and a short desktop map starts in view", async ({
  page,
}) => {
  await page.setViewportSize({ width: 320, height: 740 });
  await page.goto("/");
  const input = page.locator("#pr-url");
  await expect(input).toBeVisible();
  const box = await input.boundingBox();
  expect(box!.height).toBeLessThanOrEqual(56);
  await page.setViewportSize({ width: 1440, height: 1000 });
  await choose(page, "Load demo").click();
  await page.locator(".test-row").last().click();
  await choose(page, "Focus path in Map").click();
  const nodes = page.locator(".react-flow__node");
  await expect(nodes).toHaveCount(4);
  // Fractional CSS transforms can yield an intersection ratio just below 1.
  // Require all four exact rectangles inside both the graph and the screen.
  await expect
    .poll(() =>
      nodes.evaluateAll((items) => {
        const canvas = document
          .querySelector(".react-flow")!
          .getBoundingClientRect();
        return items.every((item) => {
          const r = item.getBoundingClientRect();
          return (
            r.width > 0 &&
            r.height > 0 &&
            r.top >= Math.max(0, canvas.top) &&
            r.bottom <= Math.min(innerHeight, canvas.bottom) &&
            r.left >= Math.max(0, canvas.left) &&
            r.right <= Math.min(innerWidth, canvas.right)
          );
        });
      }),
    )
    .toBe(true);
});

test("Horizon's packaged studies distinguish recovered tests, bypasses and conditional paths", async ({
  page,
}) => {
  await page.goto("/?compare");
  await choose(page, "Trace callable").click();
  const boundary = page.locator(".horizon-boundary");
  await boundary.locator("summary").click();
  await expect(boundary).toContainText("ineligible for release");
  await expect(boundary).toContainText("25 supported prospective projects");
  await boundary.locator("summary").click();
  await expect(
    page.getByRole("heading", { name: "xlevus/python-diana" }),
  ).toBeVisible();
  await expect(page.locator(".atlas-stats")).toContainText("Atlas");
  await expect(page.locator(".atlas-stats")).toContainText("Horizon");
  await choose(page, "Recovered 6").click();
  await expect(page.locator(".atlas-row")).toHaveCount(6);
  await choose(page, "Top 3").click();
  await expect(page.locator(".atlas-row")).toHaveCount(3);
  await page.locator(".atlas-row").first().click();
  await expect(page.locator(".atlas-steps")).toContainText(
    "Changed expression",
  );
  await expect(page.locator(".atlas-steps")).toContainText("Stored value");
  await page.getByLabel("Comparison JSON").setInputFiles({
    name: "invalid.json",
    mimeType: "application/json",
    buffer: Buffer.from("{}"),
  });
  await expect(page.getByRole("alert")).toContainText("Still showing");
  await expect(page.locator(".atlas-steps")).toContainText(
    "Changed expression",
  );
  await page.goto("/?compare");
  await choose(page, "Check withdrawals").click();
  await choose(page, "Removed 2").click();
  await page.locator(".atlas-row").first().click();
  await page.locator(".horizon-cut summary").click();
  await expect(page.locator(".horizon-cut")).toContainText("parse_keys");
  await expect(page.locator(".horizon-cut mark")).toHaveCount(4);
  await expect(page.locator(".horizon-cut")).toContainText("Base");
  await expect(page.locator(".horizon-cut")).toContainText("Head");
  await page.goto("/?compare");
  await choose(page, "Inspect plugin").click();
  await choose(page, "Conditional 4").click();
  await page.locator(".atlas-row").first().click();
  await expect(page.locator(".atlas-detail")).toContainText(
    "pytest-installed-v1",
  );
  await expect(page.locator(".atlas-detail")).toContainText("pytest 7.4.4");
});
