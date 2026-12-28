import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { readComparison, parseComparison } from "../src/comparison";
import { projectionHash } from "../src/lifecycle-comparison";

function sample(name = "call") {
  return JSON.parse(
    readFileSync(
      new URL("./prism-" + name + ".json", import.meta.url),
      "utf-8",
    ),
  );
}
function fileOf(raw: unknown) {
  return new File([JSON.stringify(raw)], "prism.json");
}
test("Prism preserves a conditional recovery and an independently checked withdrawal", async () => {
  for (const name of ["call", "cut"]) {
    const raw = sample(name);
    const comparison = await readComparison(fileOf(raw));
    expect(comparison.experiment?.prism).toBe(true);
    const row = comparison.rows.find(
      (r) =>
        r.candidate.atlas?.kind ===
        (name === "call" ? "session" : "closed-call"),
    )!;
    expect(row.candidate.atlas?.head?.at(-1)?.phase).toBe("operation");
    if (name === "call") {
      expect(row.reference.rank).toBeNull();
      expect(row.candidate.rank).toBeTruthy();
      expect(row.candidate.atlas?.assumptions).toContain("http-session-v1");
    } else {
      expect(row.reference.rank).toBeTruthy();
      expect(row.candidate.rank).toBeNull();
      expect(row.candidate.withheld).toBeTruthy();
    }
  }
});
test("Prism rejects contradictory scenario, order, sites and identity including a recomputed checksum", async () => {
  for (const change of [
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].assumptions = []),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].head[0].symbol = "missing.py::x"),
    (s: ReturnType<typeof sample>, id: string) => s.order.push(id),
    (s: ReturnType<typeof sample>) => (s.candidate = "source"),
    (s: ReturnType<typeof sample>) => (s.prior.candidate = "ranking"),
    (s: ReturnType<typeof sample>) => s.order.reverse(),
    (s: ReturnType<typeof sample>, id: string) => s.proofs[id].base.pop(),
    (s: ReturnType<typeof sample>) => (s.extra = true),
  ]) {
    const raw = sample();
    change(raw.study, Object.keys(raw.study.proofs)[0]);
    expect(() => parseComparison(raw)).toThrow();
  }
  const data = sample();
  data.study.proofs[Object.keys(data.study.proofs)[0]].reason =
    "Modified evidence";
  const { checksum, ...body } = data;
  data.checksum = await projectionHash(body);
  await expect(readComparison(fileOf(data))).rejects.toThrow(/identity/);
});

test("Prism projects both orders after filtering direct edits and before applying the budget", async () => {
  const raw = sample("cut");
  raw.budget = "1";
  for (const pool of ["whole_head", "unchanged"]) {
    const { checksum, ...body } = { ...raw, pool };
    const view = await readComparison(
      fileOf({ ...body, checksum: await projectionHash(body) }),
    );
    const offset = pool === "whole_head" ? 0 : 1;
    expect(view.reference_scores.picks).toEqual([
      raw.study.prior.order[offset],
    ]);
    expect(view.candidate_scores.picks).toEqual([raw.study.order[offset]]);
    expect(view.rows.some((row) => row.direct)).toBe(!offset);
    const withheld = view.rows.find((row) => row.candidate.withheld)!;
    expect(withheld.candidate.edges).toEqual(withheld.reference.edges);
    expect(withheld.candidate.withheld).toEqual(withheld.reference.witness);
    expect(withheld.candidate.rank).toBeNull();
  }
});

test("a withdrawal requires a two-sided bypass with its original order and test intact", () => {
  for (const corrupt of [
    (s: ReturnType<typeof sample>, id: string) => delete s.proofs[id],
    (s: ReturnType<typeof sample>, id: string) => (s.proofs[id].action = "add"),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].head.at(-2).symbol = s.order[0]),
    (s: ReturnType<typeof sample>, id: string) =>
      s.proofs[id].base.splice(-2, 1),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].head[1].phase = "teardown"),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].assumptions = ["http-session-v1"]),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[s.order[0]] = s.proofs[id]),
    (s: ReturnType<typeof sample>) => s.order.reverse(),
    (s: ReturnType<typeof sample>) => s.order.pop(),
  ]) {
    const raw = sample("cut");
    corrupt(raw.study, Object.keys(raw.study.proofs)[0]);
    expect(() => parseComparison(raw)).toThrow();
  }
});

test("only the omitted DMR control shows the unresolved Prism prerequisite", async () => {
  const view = await readComparison(fileOf(sample()));
  const stops = view.rows.filter((row) =>
    row.candidate.missing_proof?.startsWith("Prism"),
  );
  expect(stops.map((row) => row.test)).toEqual([
    "tests/test_dmr_methods.py::test_validate_license_plate",
  ]);
  expect(stops[0].candidate.missing_proof).toContain(
    "No bilateral statement prefix",
  );
});
