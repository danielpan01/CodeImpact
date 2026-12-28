import { test, expect, type Page } from "@playwright/test";

async function open(page: Page, example: "call" | "cut") {
  const requests: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    if (
      request.method() !== "GET" ||
      url.hostname !== "127.0.0.1" ||
      url.pathname.startsWith("/api/")
    )
      requests.push(request.url());
  });
  await page.goto("/?compare");
  await page
    .getByLabel("Comparison JSON")
    .setInputFiles("tests/prism-" + example + ".json");
  await expect(page.locator(".atlas-caption h2")).toBeFocused();
  await expect(page.locator(".atlas-stats")).toContainText("Horizon");
  await expect(page.locator(".atlas-stats")).toContainText("Prism · combined");
  await expect(page.locator(".horizon-license")).toContainText(
    example === "call"
      ? "Copyright (c) 2022 Jazper"
      : "Copyright (c) 2023 Peter Krantz",
  );
  return requests;
}

test("a conditional recovery keeps the exact binding, revision and focus after a rejected import", async ({
  page,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: {
        async writeText() {
          throw new Error("Denied");
        },
      },
    });
  });
  const requests = await open(page, "call");
  await page.getByRole("button", { name: "Recovered 8" }).click();
  await page.getByRole("button", { name: "Top 3", exact: true }).click();
  const rows = page.locator(".atlas-row");
  await expect(rows).toHaveCount(3);
  await rows.nth(1).press("Enter");
  const detail = page.getByRole("region", { name: "Test investigation" });
  await expect(detail.locator("h3")).toBeFocused();
  await expect(detail).toContainText("http-session-v1");
  await expect(detail).toContainText("async-loop-v1");
  await expect(detail).toContainText("No network response");
  await expect(detail).toContainText("Horizon — → Prism #2");
  await detail.getByRole("button", { name: "Base", exact: true }).click();
  const call = detail
    .getByRole("list", { name: "Base evidence" })
    .getByRole("button", { name: /license_plate='GGGGGGG'/ })
    .first();
  await call.press("Enter");
  const dialog = page.getByRole("dialog");
  await expect(dialog).toContainText("Base revision");
  await expect(dialog.locator("mark")).toContainText("GGGGGGG");
  await dialog.getByRole("button", { name: "Copy source reference" }).click();
  const manual = dialog.getByLabel("Copy source reference manually");
  await expect(manual).toBeFocused();
  await expect(manual).toHaveValue(
    /Base.+tests\/test_dmr_methods.py.+test_invalid_license_plate_async/,
  );
  await page.keyboard.press("Escape");
  await expect(call).toBeFocused();
  await page.getByLabel("Comparison JSON").setInputFiles({
    name: "corrupt.json",
    mimeType: "application/json",
    buffer: Buffer.from("{}"),
  });
  await expect(page.getByRole("alert")).toContainText(
    "Still showing prism-call.json",
  );
  await expect(
    page.getByRole("button", { name: "Open comparison" }),
  ).toBeFocused();
  await expect(call).toBeVisible();
  await expect(rows.nth(1)).toHaveAttribute("aria-current", "true");
  expect(requests).toEqual([]);
});

test("a withdrawal shows the excluding argument and retains the original fallback", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "dark" });
  const requests = await open(page, "cut");
  await page.getByRole("button", { name: "Removed 5" }).click();
  const row = page
    .locator(".atlas-row")
    .filter({ hasText: "test_split_subtitle" })
    .first();
  await row.click();
  const detail = page.getByRole("region", { name: "Test investigation" });
  await expect(detail).toContainText("Bypassed change");
  await expect(detail).toContainText("Bound value 'greedy'");
  const guard = detail.getByRole("button", { name: /Guard.*Bound value/ });
  await guard.click();
  await expect(page.getByRole("dialog").locator("mark")).toHaveText(
    'method == "greedy"',
  );
  await page.keyboard.press("Escape");
  await expect(guard).toBeFocused();
  await detail.getByText("Compare engine records", { exact: true }).click();
  const records = detail.locator(".comparison-proof.candidate");
  await expect(records).toContainText("Withheld evidence");
  await expect(records).toContainText("Conservative module/import dependency");
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await detail.locator("h3").press("Escape");
  await expect(row).toBeFocused();
  await page.getByRole("button", { name: "All examples" }).click();
  await expect(
    page.getByRole("button", { name: "Open comparison" }),
  ).toBeFocused();
  expect(requests).toEqual([]);
});
