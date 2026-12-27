import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { checklist, coverage, manifest } from "../src/investigation";
import { reviewMarkdown } from "../src/review-plan";
import type { Report } from "../src/types";

const report: Report = JSON.parse(
  readFileSync("tests/quality/fixtures/demo.json", "utf-8"),
);
test("manifest binds each visible stable ID to its analysis rank", () => {
  const [first, last] = report.recommendations;
  const payload = manifest(report, [last, first], { 1: "reviewed" });
  expect(payload.tests.map((t) => t.rank)).toEqual([2, 1]);
  expect(payload.tests[0].status).toBe("reviewed");
  expect(() => manifest(report, [last, last], {})).toThrow();
  expect(() =>
    manifest(report, [{ ...last, symbol: "bad.py::test_unknown" }], {}),
  ).toThrow();
  expect(() =>
    manifest(report, [{ ...first, evidence_path: ["other.py::fn"] }], {}),
  ).toThrow();
});

test("Markdown preserves visible labels without hidden direction or control overrides", () => {
  const summary = reviewMarkdown(
    { ...report, label: "project\u202e.py\x01" },
    {},
  );
  expect(summary).toContain("project\\u202e.py\\u0001");
});
test("do not interchange discovery, no changes, no path and source failure", () => {
  expect(
    coverage({ ...report, removed: report.nodes.map((n) => n.id) }).discovered,
  ).toBe(0);
  expect(coverage({ ...report, changes: [] }).reason).toContain("No changed");
  expect(coverage(report).files).toBe(1);
  expect(
    coverage({
      ...report,
      source_files: report.source_files.map((f) => ({
        ...f,
        after: { parse_status: "unparseable", text: "break" },
      })),
    }).unparsed,
  ).toBe(report.source_files.length);
  const mixed = {
    ...report.recommendations[1],
    path_revision: "mixed" as const,
  };
  expect(checklist(report, mixed).join(" ")).toContain("same revision");
});

test("ambiguous or incomplete stored review status cannot mark a plan reviewed", async () => {
  const { readDecisions } = await import("../src/review-plan");
  const key = "0".repeat(64);
  const original = Object.getOwnPropertyDescriptor(globalThis, "localStorage");
  try {
    for (const entries of [
      [
        [key, { 0: "reviewed" }],
        [key, { 0: "followUp" }],
      ],
      [[key, ["reviewed"]]],
      [[key, { 0: "reviewed", 2: "reviewed" }]],
      [[key, { 0: "reviewed", 1: "passed" }]],
      [
        [key, { 0: "reviewed" }],
        ...Array.from({ length: 11 }, (_, i) => [
          String(i + 1).padStart(64, "0"),
          {},
        ]),
        [key, { 0: "followUp" }],
      ],
    ]) {
      Object.defineProperty(globalThis, "localStorage", {
        configurable: true,
        value: { getItem: () => JSON.stringify(entries) },
      });
      expect(readDecisions(key, 2)).toEqual({});
    }
  } finally {
    if (original) Object.defineProperty(globalThis, "localStorage", original);
    else Reflect.deleteProperty(globalThis, "localStorage");
  }
});
