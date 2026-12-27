import { expect, test } from "@playwright/test";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { parseComparison, readComparison } from "../src/comparison";
import { selection } from "../src/comparison-selection";

const fixture = readFileSync(
  new URL("../src/atlas-example.json", import.meta.url),
  "utf8",
);
const data = () => JSON.parse(fixture);
const file = (value: unknown) =>
  new File([JSON.stringify(value)], "atlas.json");

test("Atlas uses tied review evidence, local cuts and distinct graph and proof identities", async () => {
  const input = data();
  const view = await readComparison(file(input));
  expect(view.case).toBe("parcel_rates");
  const hit = view.rows.find((row) => row.test.endsWith("test_express_rate"))!;
  const skip = view.rows.find((row) =>
    row.test.endsWith("test_standard_rate"),
  )!;
  const upgrade = view.rows.find((row) =>
    row.test.endsWith("test_express_invoice"),
  )!;
  const extra = view.rows.find((row) =>
    row.test.endsWith("test_quote_is_callable"),
  )!;
  expect(selection(hit, "all").matches).toMatchObject({
    conditional: true,
    added: true,
    recovered: true,
  });
  expect(selection(skip, "all").matches).toMatchObject({
    removed: true,
    unnecessary: true,
  });
  expect(selection(upgrade, "all").matches).toMatchObject({
    stronger: true,
    evidence: true,
  });
  expect(selection(extra, "all").matches).toMatchObject({
    noisy: true,
    blocked: true,
  });
  expect(selection(extra, "1").matches).toMatchObject({ noisy: false });
  expect(hit.candidate.witness).toBeNull();
  expect(skip.candidate.withheld?.reason).toContain("Conservative");
  expect(view.candidate_scores.picks).toHaveLength(4);
});

test("Atlas rejects contradictory projections and does not accept signatures from files", async () => {
  type Demo = ReturnType<typeof data>;
  const select = (v: Demo) =>
    v.study.rows.find((r: { test: string }) =>
      r.test.endsWith("test_express_rate"),
    );
  const edits: ((v: Demo) => void)[] = [
    (v) => (v.version = "atlas-v2"),
    (v) => (v.study.review = "verified"),
    (v) => (v.study.reference = "shipped"),
    (v) => (select(v).inherited = "pytest-json-v1"),
    (v) => (v.study.candidate = "random"),
    (v) => v.study.counts[1]++,
    (v) => v.study.rows.push(v.study.rows[0]),
    (v) => (v.study.rows[0].test = "../tests.py::test_ok"),
    (v) => (select(v).rank = 2),
    (v) => (select(v).rank = null),
    (v) => (select(v).proof.action = "upgrade"),
    (v) => (select(v).proof.assumptions = ["imaginary"]),
    (v) => (select(v).proof.assumptions = ["flask-registration-v1"]),
    (v) => (select(v).proof.assumptions = [["pytest-explicit-v1"]]),
    (v) => (select(v).proof.head.at(-1).phase = "binding"),
    (v) => (select(v).proof.base[0].symbol = "courier/rates.py::quote"),
    (v) => (select(v).proof.head[1].site[0] = 0),
    (v) => (select(v).proof.head[1].site[1] = 500_000),
    (v) => (select(v).proof.base[2].phase = "..."),
    (v) => delete select(v).proof.base,
    (v) => delete select(v).proof,
    (v) => (select(v).proof.head[0].site[3] = 900),
    (v) => (select(v).proof.head[1].receiver = "forged"),
    (v) => v.study.targets["courier/rates.py::quote"].head[1]--,
    (v) => delete v.study.provenance.files["courier/plugin.py"].head,
    (v) => (v.study.definitions["unused.py::extra"] = { base: [1, 2] }),
    (v) => (v.study.provenance.inputs_sha256 = "123"),
    (v) => (v.study.graph.source = null),
    (v) => (v.study.rows[0].reference.rank = null),
    (v) =>
      (v.study.rows[0].reference.witness.evidence_edges[0] = "a".repeat(64)),
  ];
  for (const edit of edits) {
    const v = data();
    edit(v);
    expect(() => parseComparison(v), String(edit)).toThrow();
  }
  const invalid = data();
  invalid.study.provenance.head = invalid.study.provenance.base;
  await expect(readComparison(file(invalid))).rejects.toThrow("checksum");
  const { checksum, ...rest } = invalid;
  // Authored fixture is ASCII escaped on disk; use a real recalculated checksum.
  const canonical = (s: string) =>
    s.replace(
      /[^\x00-\x7e]/g,
      (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"),
    );
  invalid.checksum = createHash("sha256")
    .update(canonical(JSON.stringify(rest)) + "\n")
    .digest("hex");
  await expect(readComparison(file(invalid))).rejects.toThrow("study");
});

test("missing history cannot imply promotion, demotion or unchanged recommendations", async () => {
  const view = await readComparison(file(data()));
  const pick = view.rows.find((r) => r.test.endsWith("test_express_invoice"))!;
  const blocker = view.rows.find((r) => r.test.endsWith("test_dynamic_rate"))!;
  const unknown = { ...pick.reference, witness: null, unavailable: true };
  const matches = (
    reference: typeof pick.reference,
    candidate: typeof pick.reference,
  ) => selection({ ...pick, reference, candidate }, "all").matches;
  expect(matches(unknown, pick.candidate).stronger).toBe(false);
  expect(matches(pick.candidate, unknown).weaker).toBe(false);
  expect(matches(unknown, unknown).unchanged).toBe(false);
  expect(matches(blocker.reference, blocker.reference).unchanged).toBe(false);
  expect(matches(pick.reference, pick.reference).unchanged).toBe(true);
});

test("experimental assumptions cannot justify withholding, or a bypass prove execution", () => {
  const v = data();
  const proofs = v.study.rows.map((r: { proof: unknown }) => r.proof);
  const find = (action: string) =>
    proofs.find((p: { action: string } | null) => p?.action === action);
  const addition = find("add");
  addition.base.at(-2).phase = "bypass";
  expect(() => parseComparison(v)).toThrow("bypass");
  addition.base.at(-2).phase = "guard";
  find("exclude").assumptions = ["pytest-explicit-v1"];
  expect(() => parseComparison(v)).toThrow("scenario");
});

test("withheld origin keeps the original module boundaries separately from the bypass", async () => {
  const view = await readComparison(file(data()));
  const row = view.rows.find((r) => r.test.endsWith("test_standard_rate"))!;
  expect(row.candidate.withheld?.evidence_path.at(-1)).toBe(
    "courier/rates.py::<module>",
  );
  expect(row.candidate.target).toEqual(row.reference.target);
  for (const revision of ["base", "head"] as const) {
    expect(row.candidate.target?.[revision]).toEqual([
      "courier/rates.py",
      1,
      8,
    ]);
    const step = row.candidate.atlas![revision]!.at(-1)!;
    expect(step.symbol).toBe("courier/rates.py::quote");
    expect(step.site).toEqual([3, 15, 3, 17]);
  }
});
