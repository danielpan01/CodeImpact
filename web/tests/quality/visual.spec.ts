import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { layouts, renderState, settle, type State, type Theme } from "./states";

// Reuse unchanged captures by name. Keep earlier generations intact when
// introducing reviewed screenshots of the updated recommendation workspace.
type VisualCase = [
  state: State,
  layout: keyof typeof layouts,
  theme: Theme,
  selector?: string,
  prefix?: string,
];
const cases: VisualCase[] = [
  ["entry", "desktop", "light"],
  ["entry", "phone", "dark", undefined, "offline-"],
  ["saved-report", "desktop", "light"],
  ["saved-report", "phone", "dark"],
  ["tests", "desktop", "light"],
  ["tests", "desktop", "dark"],
  ["tests", "phone", "light"],
  ["review-limit", "desktop", "light"],
  ["comparison", "desktop", "dark", undefined, "semantic-"],
  ["comparison", "phone", "light", ".comparison", "semantic-"],
  ["review-plan", "desktop", "light", ".review-plan-dialog"],
  ["review-plan", "phone", "dark", ".review-plan-dialog", ""],
  ["evidence", "phone", "dark", ".detail-panel"],
  ["map", "desktop", "dark", ".explorer-layout"],
  ["changes", "desktop", "light", ".explorer-layout"],
  ["mixed", "phone", "dark", ".app-shell"],
  ["deleted", "phone", "light", ".graph-panel"],
  ["diagnostics", "desktop", "light", ".diagnostics", ""],
  ["diagnostics", "phone", "dark", ".diagnostics"],
  ["empty", "phone", "light", ".app-shell"],
  ["zero-discovery", "desktop", "dark", undefined, "review-workspace-"],
  ["error", "phone", "dark", undefined, "offline-"],
  ["loading", "desktop", "light", undefined, "offline-"],
];

for (const [state, layout, theme, selector, prefix = "impact-"] of cases) {
  test.describe(`${state}-${layout}-${theme}`, () => {
    test.use({
      viewport: layouts[layout],
      isMobile: layout === "phone",
      hasTouch: layout === "phone",
    });
    test("appearance", async ({ page, browser }, info) => {
      const environment = JSON.parse(
        readFileSync(
          new URL("../../quality-environment.json", import.meta.url),
          "utf8",
        ),
      );
      expect(browser.version()).toBe(environment.chromium);
      const errors: string[] = [];
      page.on("pageerror", (error) => errors.push(error.message));
      const { release } = await renderState(page, state, theme);
      if (state === "zero-discovery") {
        // Capture the empty-state heading and action. Browser/axe checks exercise
        // the expanded explanation, including scrolling to its final paragraph.
        await page.locator(".discovery-scope summary").click();
      }
      if (["mixed", "empty"].includes(state))
        await page.evaluate(() => window.scrollTo(0, 0));
      if (state === "tests" && layout === "phone") {
        await page.evaluate(() => window.scrollTo(0, 0));
        await expect(page.locator(".test-row").first()).toBeInViewport({
          ratio: 1,
        });
      }
      await settle(page);
      if (process.env.QUALITY_PROBE === "visual" && state === "entry") {
        // Explicit failure probe, isolated to test DOM. Updates refuse this flag.
        await page.addStyleTag({
          content:
            ".primary { border-radius: 0 !important; background: #ff00ff !important; }",
        });
      }
      const target = selector ? page.locator(selector) : page;
      const name = `${prefix}${state}-${layout}-${theme}.png`;
      try {
        if (process.env.QUALITY_MODE === "preview") {
          await target.screenshot({
            path: info.outputPath(name),
            animations: "disabled",
            caret: "hide",
            scale: "css",
          });
        } else {
          await expect(target).toHaveScreenshot(name);
        }
      } finally {
        release();
      }
      if (state === "error") {
        await page
          .getByRole("button", { name: "Retry demo", exact: true })
          .click();
        await expect(page.locator(".test-row")).toHaveCount(3);
      }
      expect(errors).toEqual([]);
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
    });
  });
}
