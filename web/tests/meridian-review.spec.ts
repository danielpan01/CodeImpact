import { test, expect } from "@playwright/test";

test("review competing owners independently of predictions", async ({
  page,
}) => {
  await page.goto("/?compare");
  const panel = page.getByRole("region", { name: "Ownership checks" });
  await panel.locator("summary").press("Enter");
  await expect(panel).toContainText("Fallback restored");
  await expect(panel).toContainText("p._str");
  await panel.getByRole("combobox").selectOption("metaclass");
  await expect(panel).toContainText("Claim rejected");
  await expect(panel).toContainText("__class__");
  await panel.getByRole("combobox").selectOption("script_import");
  await expect(panel).toContainText("shop/argparse.py");
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
});
test("trace a conditional recovery and retain budget and focus on rejection", async ({
  page,
}) => {
  await page.goto("/?compare");
  await page.getByRole("button", { name: "Trace socket call" }).press("Enter");
  await expect(page.locator(".atlas-caption h2")).toBeFocused();
  await expect(page.locator(".atlas-caption h2")).toBeInViewport();
  await expect(page.locator(".atlas-stats")).toContainText("Prism");
  await expect(page.locator(".atlas-stats")).toContainText(
    "Meridian · combined",
  );
  await page.getByRole("button", { name: "Recovered 4" }).click();
  await page.getByRole("button", { name: "Top 1", exact: true }).click();
  const row = page.locator(".atlas-row");
  await row.press("Enter");
  const detail = page.getByRole("region", { name: "Test investigation" });
  await expect(detail).toContainText("socket-setup-v1");
  await expect(detail).toContainText("Prism — → Meridian #1");
  await detail.getByRole("button", { name: "Base", exact: true }).click();
  const site = detail
    .getByRole("list", { name: "Base evidence" })
    .getByRole("button")
    .last();
  await site.press("Enter");
  await expect(page.getByRole("dialog")).toContainText("Base revision");
  await page.keyboard.press("Escape");
  await expect(site).toBeFocused();
  await page.getByLabel("Comparison JSON").setInputFiles({
    name: "bad.json",
    mimeType: "application/json",
    buffer: Buffer.from("{}"),
  });
  await expect(page.getByRole("alert")).toContainText(
    "Still showing dgzlopes/tcp-latency",
  );
  await expect(row).toHaveAttribute("aria-current", "true");
  await expect(site).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});
test("withdrawal exposes prior graph and guard", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.goto("/?compare");
  await page.getByRole("button", { name: "Check default argument" }).click();
  await page.getByRole("button", { name: "Removed 1" }).click();
  await page.locator(".atlas-row").click();
  const detail = page.getByRole("region", { name: "Test investigation" });
  await expect(detail).toContainText("Bypassed change");
  await expect(detail).toContainText("convert_to_data_type");
  await detail.getByText("Compare engine records", { exact: true }).click();
  await expect(detail).toContainText("Withheld evidence");
  await page.getByRole("button", { name: "All examples" }).click();
  await expect(
    page.getByRole("button", { name: "Open comparison" }),
  ).toBeFocused();
});
