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
  ["entry", "desktop", "light", undefined, "horizon-"],
  ["entry", "phone", "dark", undefined, "horizon-"],
  ["saved-report", "desktop", "light", undefined, "horizon-"],
  ["saved-report", "phone", "dark", undefined, "horizon-"],
  ["tests", "desktop", "light", undefined, "horizon-"],
  ["tests", "desktop", "dark", undefined, "horizon-"],
  ["tests", "phone", "light", undefined, "horizon-"],
  ["review-limit", "desktop", "light", undefined, "horizon-"],
  ["refine", "phone", "light", ".refine-dialog", "horizon-"],
  ["comparison-collision", "desktop", "dark", ".collision-review", "horizon-"],
  [
    "comparison-horizon-recovered",
    "desktop",
    "light",
    ".atlas-workspace",
    "horizon-",
  ],
  ["comparison-horizon-bypass", "phone", "dark", ".atlas-detail", "horizon-"],
  ["comparison-atlas", "desktop", "light", ".atlas-workspace", ""],
  ["comparison-atlas-source", "phone", "dark", ".atlas-source", ""],
  ["comparison-lifecycle", "desktop", "light", ".comparison", ""],
  ["comparison-source", "phone", "dark", ".lifecycle-dialog", ""],
  ["trace-review", "desktop", "light", ".explorer-layout", "horizon-"],
  ["comparison", "desktop", "dark", undefined, "semantic-"],
  ["comparison", "phone", "light", ".comparison", "semantic-"],
  ["review-plan", "desktop", "light", ".review-plan-dialog", "horizon-"],
  ["review-plan", "phone", "dark", ".review-plan-dialog", "horizon-"],
  ["evidence", "phone", "dark", ".detail-panel", "horizon-"],
  ["map", "desktop", "dark", ".explorer-layout", "horizon-"],
  ["changes", "desktop", "light", ".explorer-layout", "horizon-"],
  ["mixed", "phone", "dark", ".app-shell", "horizon-"],
  ["deleted", "phone", "light", ".graph-panel", "horizon-"],
  ["diagnostics", "desktop", "light", ".diagnostics", "horizon-"],
  ["diagnostics", "phone", "dark", ".diagnostics", "horizon-"],
  ["empty", "phone", "light", ".app-shell", "horizon-"],
  ["zero-discovery", "desktop", "dark", undefined, "horizon-"],
  ["error", "phone", "dark", undefined, "horizon-"],
  ["loading", "desktop", "light", undefined, "horizon-"],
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
        await expect(
          page.locator(".empty-tests .empty-state > .icon"),
        ).toBeInViewport({
          ratio: 1,
        });
      }
      if (state.startsWith("comparison-horizon-")) await page.mouse.move(0, 0);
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
