import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { parseComparison, readComparison } from "../src/comparison";
import { projectionHash } from "../src/lifecycle-comparison";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { Excerpt } from "../src/AtlasTimeline";
import { parseStep } from "../src/atlas-comparison";

test("source byte offsets preserve multibyte fragments and literal content", () => {
  const step = parseStep(
    {
      phase: "argument",
      symbol: "cafe.py::label",
      site: [3, 2, 3, 9],
      detail: "Literal boundary",
      snippet: "α\ufeff🐱β",
    },
    false,
    true,
  );
  expect(renderToStaticMarkup(createElement(Excerpt, { step }))).toBe(
    "α<mark>\ufeff🐱</mark>β",
  );
  expect(() =>
    parseStep({ ...step, site: [3, 2, 3, 8] }, false, true),
  ).toThrow();
});

const template = readFileSync(
  new URL("horizon-example.json", import.meta.url),
  "utf8",
);
function illustration() {
  return JSON.parse(template);
}
test("Horizon retains Atlas membership separately from the driver scenario", async () => {
  const raw = illustration();
  const view = parseComparison(raw);
  expect(view.reference).toBe("atlas");
  expect(view.candidate_scores.picks).toEqual(raw.study.order);
  expect(view.reference_scores.picks.length).toBe(
    view.candidate_scores.picks.length - 1,
  );
  const { checksum, ...signed } = raw;
  raw.checksum = await projectionHash(signed);
  await expect(
    readComparison(new File([JSON.stringify(raw)], "forged.json")),
  ).rejects.toThrow(/study identity/);
});
test("Horizon refuses detached decisions, missing conditions, contradictory order and owner drift", () => {
  const bad = [
    (s: ReturnType<typeof illustration>["study"]) => s.order.push(s.order[0]),
    (s: ReturnType<typeof illustration>["study"]) => s.order.pop(),
    (s: ReturnType<typeof illustration>["study"]) =>
      (s.scenario.repository = "unrelated"),
    (s: ReturnType<typeof illustration>["study"]) => (s.candidate = "unknown"),
    (s: ReturnType<typeof illustration>["study"]) => (s.candidate = "source"),
    (s: ReturnType<typeof illustration>["study"]) =>
      (s.atlas.review = "verified"),
    (s: ReturnType<typeof illustration>["study"]) => (s.proofs["unknown"] = {}),
    (s: ReturnType<typeof illustration>["study"]) =>
      (s.diagnostics["unknown"] = "text"),
    (s: ReturnType<typeof illustration>["study"]) =>
      (s.diagnostics[s.order[0]] = "\nBad"),
    (s: ReturnType<typeof illustration>["study"]) =>
      (s.definitions[s.order[0]] = { head: [1, 1] }),
    (s: ReturnType<typeof illustration>["study"]) =>
      (s.scenario.rows[0].label = "fabricated"),
  ];
  for (const corrupt of bad) {
    const input = illustration();
    corrupt(input.study);
    expect(() => parseComparison(input)).toThrow();
  }
});

function sample(name: string) {
  return JSON.parse(
    readFileSync(
      new URL("../src/horizon-" + name + ".json", import.meta.url),
      "utf8",
    ),
  );
}

test("empty Horizon comparisons keep unranked clues attached to their head sites", async () => {
  const raw = sample("preprocess");
  const view = await readComparison(
    new File([JSON.stringify(raw)], "preprocess.json"),
  );
  expect(view.candidate_scores.picks).toEqual([]);
  expect(view.experiment?.questions).toHaveLength(2);
  const bad = [
    (s: typeof raw.study) => s.questions.push(s.questions[0]),
    (s: typeof raw.study) => (s.questions[0].phase = "invocation"),
    (s: typeof raw.study) => (s.questions[0].detail = "Confirmed"),
    (s: typeof raw.study) => (s.questions[0].site[0] = 999999),
    (s: typeof raw.study) => {
      const ranges = s.definitions[s.questions[0].symbol];
      ranges.base = ranges.head;
      delete ranges.head;
    },
    (s: typeof raw.study) => s.order.push(s.questions[0].symbol),
    (s: typeof raw.study) => (s.coverage = null),
  ];
  for (const corrupt of bad) {
    const copy = structuredClone(raw);
    corrupt(copy.study);
    expect(() => parseComparison(copy)).toThrow();
  }
});

test("Horizon browser pins authenticate each bundled study independently", async () => {
  for (const name of ["inject", "freezer", "keys"]) {
    const raw = sample(name);
    const view = await readComparison(
      new File([JSON.stringify(raw)], name + ".json"),
    );
    expect(view.experiment?.horizon).toBe(true);
    const sid = Object.keys(raw.study.proofs)[0];
    raw.study.proofs[sid].reason = "Claim of unsupported execution";
    const { checksum, ...signed } = raw;
    raw.checksum = await projectionHash(signed);
    await expect(
      readComparison(new File([JSON.stringify(raw)], name + ".json")),
    ).rejects.toThrow(/study identity/);
  }
});
test("Horizon rejects unsupported claims even before a projection check", () => {
  for (const key of ["inject", "freezer", "keys"]) {
    const original = sample(key);
    const sid = Object.keys(original.study.proofs)[0];
    const bad = [
      (p: typeof original.study) => delete p.base,
      (p: typeof original.study) => (p.head[0].symbol = "bad.py::f"),
      (p: typeof original.study) => (p.assumptions = ["pytest-explicit-v1"]),
      (p: typeof original.study) => (p.head[2].phase = "test"),
      (p: typeof original.study) => (p.head[2].site[0] = 999999),
      (p: typeof original.study) => (p.head.at(-1).phase = "invocation"),
      (p: typeof original.study) => (p.action = "restore"),
      ...(key === "keys"
        ? [
            (p: typeof original.study) => delete p.routes.base,
            (p: typeof original.study) => (p.routes.head.operations = []),
            (p: typeof original.study) =>
              (p.routes.head.provider = "bad.py::f"),
            (p: typeof original.study) =>
              (p.routes.head.operations[0].site[1] = 9999),
          ]
        : []),
    ];
    for (const corrupt of bad) {
      const raw = structuredClone(original);
      corrupt(raw.study.proofs[sid]);
      expect(() => parseComparison(raw)).toThrow();
    }
    original.study.questions = [original.study.proofs[sid].head[0]];
    expect(() => parseComparison(original)).toThrow();
  }
});
