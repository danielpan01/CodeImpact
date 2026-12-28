import { expect, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import type { Report } from "../../src/types";
import { showEvidence } from "../helpers";
import { exampleComparison } from "../comparison-example";
import { semanticExample } from "../semantic-example";

export const states = [
  "entry",
  "saved-report",
  "saved-file-error",
  "tests",
  "review-limit",
  "comparison",
  "comparison-error",
  "comparison-lifecycle",
  "comparison-atlas",
  "comparison-atlas-source",
  "comparison-atlas-miss",
  "comparison-atlas-start",
  "comparison-horizon-recovered",
  "comparison-horizon-bypass",
  "comparison-horizon-plugin",
  "comparison-horizon-empty",
  "comparison-meridian-recovery",
  "comparison-meridian-ownership",
  "comparison-prism-recovery",
  "comparison-prism-withdrawal",
  "comparison-collision",
  "refine",
  "checklist",
  "comparison-source",
  "trace-review",
  "trace-assumptions",
  "comparison-withheld",
  "review-plan",
  "evidence",
  "map",
  "changes",
  "mixed",
  "deleted",
  "diagnostics",
  "empty",
  "zero-discovery",
  "error",
  "pilot",
] as const;
export type State = (typeof states)[number] | "loading";
export type Theme = "light" | "dark";
export const layouts = {
  desktop: { width: 1440, height: 900 },
  phone: { width: 390, height: 844 },
};

const manifest = JSON.parse(
  readFileSync(new URL("./fixtures/manifest.json", import.meta.url), "utf8"),
);
const reports = Object.fromEntries(
  ["demo", "mixed", "large", "unsupported-discovery"].map((name) => [
    name,
    readReport(name),
  ]),
);
function readReport(name: string): Report {
  const data = readFileSync(
    new URL(`./fixtures/${name}.json`, import.meta.url),
    "utf8",
  );
  expect(
    createHash("sha256").update(data).digest("hex"),
    `${name} fixture integrity`,
  ).toBe(manifest[name].report_sha256);
  const input = readFileSync(
    new URL(`../../../${manifest[name].input}`, import.meta.url),
  );
  expect(
    createHash("sha256").update(input).digest("hex"),
    `${name} input integrity`,
  ).toBe(manifest[name].input_sha256);
  return JSON.parse(data) as Report;
}

export async function renderState(page: Page, state: State, theme: Theme) {
  await page.emulateMedia({ colorScheme: theme });
  if (state.startsWith("comparison")) {
    await page.route("**/*", async (route) => {
      const url = new URL(route.request().url());
      if (
        url.origin !== "http://127.0.0.1:5176" ||
        url.pathname.startsWith("/api/")
      )
        throw new Error("Unexpected request from offline viewer");
      return route.continue();
    });
    await page.goto("/?compare");
    await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
    if (state === "comparison-collision") {
      await page.getByRole("button", { name: "Inspect collision" }).click();
      await expect(page.getByRole("dialog")).toContainText(
        "Horizon keeps the fallback",
      );
      return { release: () => {} };
    }
    if (state === "comparison-meridian-recovery") {
      await page.getByRole("button", { name: "Trace socket call" }).click();
      await page.getByRole("button", { name: "Recovered 4" }).click();
      await page.locator(".atlas-row").first().click();
      await expect(page.locator(".prism-site")).toBeVisible();
      return { release: () => {} };
    }
    if (state === "comparison-meridian-ownership") {
      await page
        .getByRole("region", { name: "Ownership checks" })
        .locator("summary")
        .click();
      await expect(
        page.getByText("Fallback restored", { exact: true }),
      ).toBeVisible();
      return { release: () => {} };
    }
    if (
      state === "comparison-prism-recovery" ||
      state === "comparison-prism-withdrawal"
    ) {
      const cut = state === "comparison-prism-withdrawal";
      await page
        .getByLabel("Comparison JSON")
        .setInputFiles(cut ? "tests/prism-cut.json" : "tests/prism-call.json");
      await page
        .getByLabel("Show tests")
        .selectOption(cut ? "removed" : "recovered");
      await page
        .locator(".atlas-row")
        .filter({
          hasText: cut
            ? "test_split_subtitle"
            : "test_invalid_license_plate_async",
        })
        .first()
        .click();
      await expect(page.locator(".prism-site")).toBeVisible();
      if (cut) await page.locator(".atlas-records summary").click();
      return { release: () => {} };
    }
    if (state === "comparison-horizon-empty") {
      await page.getByRole("button", { name: "Investigate misses" }).click();
      await page.locator(".horizon-questions summary").click();
      await expect(page.locator(".horizon-questions li")).toHaveCount(2);
      await expect(page.locator(".horizon-questions")).toContainText(
        "mimicbot/cli.py",
      );
      return { release: () => {} };
    }
    if (
      state === "comparison-horizon-recovered" ||
      state === "comparison-horizon-bypass" ||
      state === "comparison-horizon-plugin"
    ) {
      const [name, filter] =
        state === "comparison-horizon-recovered"
          ? ["Trace callable", "recovered"]
          : state === "comparison-horizon-bypass"
            ? ["Check withdrawals", "removed"]
            : ["Inspect plugin", "conditional"];
      await page.getByRole("button", { name, exact: true }).click();
      await page.getByLabel("Show tests").selectOption(filter);
      await page.locator(".atlas-row").first().click();
      await expect(page.locator(".atlas-terminal")).toBeVisible();
      if (filter === "removed")
        await page.locator(".horizon-cut summary").click();
      if (filter === "conditional")
        await expect(page.locator(".atlas-detail")).toContainText(
          "pytest-installed-v1",
        );
      return { release: () => {} };
    }
    if (state === "comparison-atlas-start") {
      await expect(
        page.getByRole("button", { name: "Investigate rates" }),
      ).toBeVisible();
      expect(
        await page.locator(".atlas-preview code").allTextContents(),
      ).toEqual([
        "def quote(service):",
        '    if service == "express":',
        "−       return 12",
        "+       return 18",
        "    return 4",
      ]);
      return { release: () => {} };
    }
    if (
      state === "comparison-atlas" ||
      state === "comparison-atlas-source" ||
      state === "comparison-atlas-miss"
    ) {
      await page.getByRole("button", { name: "Investigate rates" }).click();
      const missed = state === "comparison-atlas-miss";
      if (missed) await page.getByLabel("Show tests").selectOption("missed");
      await page.locator(".atlas-row").first().click();
      if (missed) {
        await expect(page.locator(".atlas-gap")).toContainText(
          "Dynamic fixture lookup",
        );
      } else if (state === "comparison-atlas-source") {
        await page.getByRole("button", { name: /Changed expression/ }).click();
        await expect(page.getByRole("dialog")).toBeVisible();
      } else {
        await expect(page.locator(".atlas-steps li")).toHaveCount(8);
        await expect(page.locator(".atlas-condition")).toContainText(
          "pytest 7.4.4",
        );
      }
      return { release: () => {} };
    }
    if (state === "comparison-lifecycle" || state === "comparison-source") {
      await page.getByRole("button", { name: "Explore example" }).click();
      await page
        .getByLabel("Show tests")
        .selectOption(
          state === "comparison-lifecycle" ? "conditional" : "recovered",
        );
      await page.locator(".comparison-row > summary").first().click();
      if (state === "comparison-source") {
        await page.getByRole("button", { name: /Changed operation/ }).click();
        await expect(page.getByRole("dialog")).toBeVisible();
      } else {
        await page.locator(".lifecycle-contract summary").click();
        await expect(page.locator(".lifecycle-steps")).toBeVisible();
      }
      return { release: () => {} };
    }
    await page.getByLabel("Comparison JSON").setInputFiles({
      name: "comparison.json",
      mimeType: "application/json",
      buffer: Buffer.from(
        state === "comparison"
          ? JSON.stringify(exampleComparison())
          : state === "comparison-withheld"
            ? JSON.stringify(semanticExample())
            : "{}",
      ),
    });
    if (state === "comparison-withheld") {
      await page.getByRole("button", { name: "Removed 1" }).click();
      await page.locator(".comparison-row > summary").click();
      const proof = page.locator(".comparison-proof.candidate");
      await expect(proof).toContainText("Withheld evidence");
      await proof.getByText("Source locations").click();
      await proof.locator(".revision-evidence summary").last().click();
    } else if (state === "comparison") {
      await page.locator(".comparison-row summary").first().click();
      await expect(page.locator(".comparison-proof").first()).toBeVisible();
    } else {
      await expect(page.getByRole("alert")).toBeVisible();
    }
    return { release: () => {} };
  }
  const fixture = ["mixed", "deleted"].includes(state)
    ? "mixed"
    : state === "diagnostics"
      ? "large"
      : state === "zero-discovery"
        ? "unsupported-discovery"
        : "demo";
  const report = reports[fixture];
  let attempts = 0;
  let release: () => void = () => {};
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  // All API inputs are local. Unexpected API/external requests fail the test.
  await page.route("**/*", async (route) => {
    const url = new URL(route.request().url());
    if (url.origin !== "http://127.0.0.1:5176")
      throw new Error(`Unexpected external request: ${url.origin}`);
    if (url.pathname === "/api/config")
      return route.fulfill({ json: { access_required: state === "pilot" } });
    if (
      url.pathname === "/api/demo" ||
      (fixture !== "demo" && url.pathname === "/api/analyze")
    ) {
      if (state === "loading") await held;
      if (state === "error" && attempts++ === 0)
        return route.fulfill({
          status: 503,
          json: {
            detail: {
              code: "upstream_unavailable",
              message:
                "The analysis service is temporarily unavailable. Try again.",
              retryable: true,
            },
          },
        });
      return route.fulfill({ json: report });
    }
    if (url.pathname.startsWith("/api/"))
      throw new Error(`Unexpected API request: ${url.pathname}`);
    return route.continue();
  });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
  await expect(
    page.getByRole("button", { name: "Analyze PR", exact: true }),
  ).toBeVisible();
  if (state === "pilot")
    await expect(page.getByLabel("Pilot access key")).toBeVisible();
  if (["entry", "pilot"].includes(state)) return { release };
  if (state === "saved-file-error" || state === "saved-report") {
    await page.getByLabel("Saved report JSON").setInputFiles({
      name: "checkout-review.json",
      mimeType: "application/json",
      buffer: Buffer.from(
        state === "saved-report" ? JSON.stringify(report) : "{}",
      ),
    });
    if (state === "saved-file-error") {
      await expect(page.getByRole("alert")).toContainText(
        "Choose an exported CodeImpact report",
      );
      await expect(
        page.getByRole("button", { name: "Open saved report" }),
      ).toBeFocused();
      return { release };
    }
    await expect(
      page.getByText("Opened from file", { exact: true }),
    ).toBeVisible();
  } else if (fixture === "demo") {
    await page.getByRole("button", { name: "Load demo", exact: true }).click();
  } else {
    const input = JSON.parse(
      readFileSync(
        new URL(`../../../${manifest[fixture].input}`, import.meta.url),
        "utf8",
      ),
    );
    await page.getByLabel("Upload snapshot JSON").setInputFiles({
      name: `${fixture}.json`,
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(input.request ?? input)),
    });
  }
  if (state === "loading") {
    await expect(page.getByRole("status")).toContainText("Loading analysis");
    return { release };
  }
  if (state === "error") {
    await expect(page.getByRole("alert")).toContainText(
      "temporarily unavailable",
    );
    await expect(
      page.getByRole("button", { name: "Retry demo", exact: true }),
    ).toBeVisible();
    return { release };
  }
  await expect(
    page.getByRole("button", { name: /^Tests \d+$/ }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator(".test-row")).toHaveCount(
    report.recommendations.length,
  );
  if (state === "trace-review" || state === "trace-assumptions") {
    await page.getByRole("button", { name: "Trace view" }).click();
    await expect(page.locator(".inline-trail").first()).toBeVisible();
  }
  if (state === "trace-assumptions") {
    await page.locator(".test-row").last().click();
    await showEvidence(page);
    await page.getByText("Review assumptions", { exact: true }).click();
    await expect(page.locator(".review-assumptions")).toContainText(
      "branch conditions",
    );
  }
  if (state === "review-limit") {
    await page.getByLabel("Review limit").selectOption("1");
    await expect(page.locator(".test-row")).toHaveCount(1);
    await expect(page.locator(".results-bar")).toContainText("2 hidden");
  }
  if (state === "refine") {
    await page.getByRole("button", { name: "Refine tests" }).click();
    await page.getByLabel("Group results").selectOption("target");
    await expect(page.getByRole("dialog")).toContainText("Download manifest");
  }
  if (state === "review-plan" || state === "checklist") {
    await page
      .getByRole("button", { name: "Review plan", exact: true })
      .click();
    const plan = page.getByRole("dialog", { name: "Review plan" });
    await plan.getByRole("button", { name: "Mark reviewed" }).click();
    await plan.getByRole("button", { name: "Next pending" }).click();
    await plan.getByRole("button", { name: "Flag follow-up" }).click();
    await plan.getByLabel("Review status").selectOption("all");
    await expect(plan.getByRole("status")).toHaveText("1 of 3 reviewed");
    await expect(plan.locator(".review-plan-footer")).toContainText(
      "Decisions are saved",
    );
    await expect(
      plan.locator('.review-plan-list [aria-pressed="true"]'),
    ).toContainText("test_checkout");
    if (state === "checklist") {
      await plan.getByText("Review checklist", { exact: true }).click();
      await plan.getByRole("checkbox").first().check();
    }
  }
  if (["tests", "evidence", "map", "changes"].includes(state)) {
    await page
      .getByRole("button", { name: /test_create_order.*Heuristic/ })
      .click();
  }
  if (state === "tests") {
    const back = page.getByRole("button", { name: "Back to results" });
    if (await back.isVisible()) await back.click();
    await expect(page.locator(".test-row.selected")).toContainText(
      "test_create_order",
    );
  }
  if (state === "zero-discovery") {
    await page.locator(".discovery-scope summary").click();
    const scopeEnd = page.locator(".discovery-scope p").last();
    await scopeEnd.scrollIntoViewIfNeeded();
    await expect(scopeEnd).toBeInViewport({ ratio: 1 });
  }
  if (["evidence", "mixed", "map", "changes", "deleted"].includes(state)) {
    await showEvidence(page);
    if (["evidence", "mixed"].includes(state))
      await page.locator(".revision-evidence summary").first().click();
    if (state === "mixed")
      await expect(page.locator(".detail-panel")).toContainText(
        "Mixed revisions",
      );
    if (state === "map") {
      await page.getByRole("button", { name: "Focus path in Map" }).click();
      await expect(page.locator(".react-flow__node")).toHaveCount(4);
      await page.getByRole("button", { name: "Fit view", exact: true }).click();
    }
    if (["changes", "deleted"].includes(state)) {
      await page.getByRole("button", { name: "Open changed code" }).click();
      await expect(
        page.getByRole("region", { name: "Before source" }),
      ).toBeVisible();
      await expect(
        page.getByRole("region", { name: "After source" }),
      ).toBeVisible();
      if (state === "deleted")
        await expect(
          page.getByRole("region", { name: "After source" }),
        ).toContainText("Empty file");
    }
  }
  if (state === "diagnostics") {
    await page.locator(".diagnostics > summary").click();
    await page
      .getByLabel("Note category", { exact: true })
      .selectOption("imports");
    await page.getByRole("button", { name: /^Unresolved imports/ }).click();
    for (const button of await page
      .locator(".diagnostic-file > h4 > button")
      .all())
      await button.click();
    await expect(page.getByRole("status", { name: "Note results" })).toHaveText(
      "3 matching notes of 3128 total",
    );
    await expect(page.locator(".diagnostic-text")).toHaveCount(3);
  }
  if (state === "empty") {
    await page
      .getByRole("searchbox", { name: "Search tests" })
      .fill("no_matching_test");
    await expect(page.locator(".test-row")).toHaveCount(0);
  }
  if (state === "zero-discovery")
    await expect(
      page.getByRole("heading", { name: "No tests discovered" }),
    ).toBeVisible();
  return { release };
}

export async function settle(page: Page) {
  await page.evaluate(() => document.fonts.ready);
  // Measured layout (including graph framing) must agree across animation frames.
  // No fixed sleeps, report masks, frozen application clocks or hidden controls.
  await page.evaluate(async () => {
    let previous = "";
    let equal = 0;
    for (let frame = 0; frame < 120; frame++) {
      await new Promise(requestAnimationFrame);
      const current = JSON.stringify(
        [
          ...document.querySelectorAll(
            "main, .explorer-layout, .react-flow__viewport, .react-flow__node, .diagnostics, dialog[open], .review-plan-summary > *, .review-plan-progress p, .review-plan-footer, .review-plan-list, .review-plan-evidence",
          ),
        ].map((el) => {
          const r = el.getBoundingClientRect();
          return [
            r.x,
            r.y,
            r.width,
            r.height,
            el.scrollTop,
            el.scrollHeight,
            getComputedStyle(el).transform,
          ];
        }),
      );
      equal = current === previous ? equal + 1 : 0;
      if (equal >= 4) return;
      previous = current;
    }
    throw new Error("Layout did not stabilize");
  });
}
