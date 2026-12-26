import { expect, test } from "@playwright/test";
import { sides, totals } from "../src/comparison-rules";
import { readFileSync } from "node:fs";
import { readComparison, parseComparison } from "../src/comparison";
import { isIllustration } from "../src/lifecycle-comparison";
import { selection } from "../src/comparison-selection";
import { semanticExample } from "./semantic-example";

const source = readFileSync(
  new URL("../src/lifecycle-example.json", import.meta.url),
  "utf8",
);
const data = () => JSON.parse(source);
const file = (input: unknown) =>
  new File([JSON.stringify(input)], "study.json");

test("lifecycle projections bind both revisions, identities and decisions", async () => {
  const view = await readComparison(file(data()));
  expect(view.rows[0].test).toContain("details");
  expect(isIllustration(view)).toBe(true);
  expect(
    isIllustration(parseComparison({ ...data(), population: "authored" })),
  ).toBe(false);
  const fixture = "tests/conftest.py::report_for";
  const details = "tests/test_report.py::test_details";
  const nested = "tests/test_report.py::test_nested";
  const target = "reports/plugin.py::JSONReport.__init__";
  const edits: ((v: ReturnType<typeof data>) => void)[] = [
    (v) => v.rows.push(v.rows[0]),
    (v) => (v.review = "approved"),
    (v) => (v.candidate = "unknown"),
    (v) => (v.candidate = "source"),
    (v) => (v.candidate = "ranking"),
    (v) => (v.candidate = "without_driver"),
    (v) => (v.candidate = "driver"),
    (v) => (v.candidate = "without_closures"),
    (v) => (v.candidate = "without_fixtures"),
    (v) => (v.rows[0].candidate.decision.kind = "unsupported rule"),
    (v) => (v.lifecycle.candidate[details].features = ["driver"]),
    (v) => (v.lifecycle.candidate[details].features = ["calls", "calls"]),
    (v) => (v.lifecycle.candidate[nested].features = ["setup"]),
    (v) => (v.rows[5].candidate.decision.operations.base = {}),
    (v) =>
      (v.rows[5].candidate.decision.operations.base.owner = [
        "tests/test_report.py",
        20,
        20,
      ]),
    (v) => {
      const test = v.rows[4].test;
      const module = "reports/plugin.py::<module>";
      for (const side of ["base", "head"]) {
        const proof = v.lifecycle.candidate[test][side];
        proof.at(-1).symbol = module;
        v.rows[4].candidate.decision.operations[side].definition = [
          "reports/plugin.py",
          ...v.lifecycle.definitions[module][side],
        ];
      }
    },
    (v) => (v.lifecycle.candidate[details].head[4].symbol = details),
    (v) => (v.rows[0].candidate.rank = 2),
    (v) => (v.evidence.reference.source = "lifecycle-flow-v1"),
    (v) => (v.evidence.candidate.source = null),
    (v) => (v.limits = {}),
    (v) => v.targets[target].head[0]++,
    (v) => v.lifecycle.definitions[fixture].base[0]++,
    (v) => v.lifecycle.definitions[details].head[0]++,
    (v) =>
      (v.lifecycle.definitions["tests/conftest.py::unused"] = { base: [1, 2] }),
    (v) => (v.lifecycle.candidate[details].base[2].site[1] = 1),
    (v) => (v.lifecycle.candidate[details].base[2].symbol = target),
    (v) => (v.lifecycle.candidate[details].base[1].kind = "driver"),
    (v) => (v.lifecycle.candidate[details].base[1].kind = "test"),
    (v) => (v.lifecycle.candidate[details].base[3].kind = "guessed"),
    (v) => (v.lifecycle.candidate[details].base[4].receiver = "rebound"),
    (v) => (v.lifecycle.candidate[details].base[4].site[0] = "../test.py"),
    (v) => (v.lifecycle.candidate[details].head[3].excerpt = "x".repeat(2049)),
    (v) => delete v.lifecycle.candidate[details].base,
    (v) => delete v.lifecycle.candidate[details],
    (v) => (v.lifecycle.candidate[details].base[1].kind = "argument"),
    (v) => delete v.lifecycle.candidate[nested].contract.pytest,
    (v) => (v.lifecycle.candidate[nested].contract.id = "unknown"),
    (v) => (v.lifecycle.candidate[nested].contract.pytest = "7.5.0"),
    (v) => (v.lifecycle.candidate[nested].contract = null),
    (v) => {
      const preview = v.rows[4];
      preview.candidate.decision.kind = "driver";
      const trace = v.lifecycle.candidate[preview.test];
      trace.contract = v.lifecycle.candidate[nested].contract;
      trace.base[1].kind = trace.head[1].kind = "driver";
    },
    (v) => (v.rows[0].candidate.decision.action = "remove"),
    (v) => (v.rows[0].candidate.decision.action = "upgrade"),
    (v) => (v.rows[4].candidate.withheld.score = 39),
    (v) => (v.rows[0].candidate.decision.operations.head.operation[1] = 2),
    (v) => (v.lifecycle.reference[details] = v.lifecycle.candidate[details]),
  ];
  for (const edit of edits) {
    const obj = data();
    edit(obj);
    expect(() => parseComparison(obj), String(edit)).toThrow();
  }
  expect(() =>
    parseComparison({ ...data(), candidate: "without_setup" }),
  ).not.toThrow();
  const altered = data();
  altered.lifecycle.candidate[details].head[4].detail = "Different receiver";
  await expect(readComparison(file(altered))).rejects.toThrow("checksum");
});

test("decision changes are distinct from path changes", () => {
  const fixture = semanticExample();
  const row = fixture.rows[1];
  row.candidate.decision = {
    action: "retain",
    kind: "guard",
    reason: "Unknown input",
    operations: fixture.rows[0].candidate.decision!.operations,
  };
  const review = parseComparison(fixture);
  const flags = selection(review.rows[1], "all").matches;
  expect(flags).toMatchObject({
    decision: true,
    evidence: false,
    selected: true,
  });
});

test("restored conservative evidence must exactly match the prior removal", () => {
  const v = data();
  const row = v.rows[4];
  [row.reference, row.candidate] = [row.candidate, row.reference];
  row.status = "enters";
  row.reference.decision.kind = "isolation";
  row.candidate.rank = 5;
  row.candidate.decision = {
    action: "retain",
    kind: "restored",
    reason: "Eager annotation unresolved.",
    operations: { base: {}, head: {} },
  };
  v.rows[3].reference.rank = 2;
  delete v.lifecycle.candidate[row.test];
  delete v.lifecycle.definitions["reports/plugin.py::preview"];
  for (const side of sides)
    for (const k of ["1", "3", "5", "10", "all"] as const)
      v.budget_scores[side][k] = totals(v.rows, side, k).counts;
  expect(() => parseComparison(v)).not.toThrow();
  row.reference.decision.kind = "unknown";
  expect(() => parseComparison(v)).toThrow();
  row.reference.decision.kind = "isolation";
  row.candidate.witness.score--;
  expect(() => parseComparison(v)).toThrow();
});
