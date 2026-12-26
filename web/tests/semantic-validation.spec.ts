import { test, expect } from "@playwright/test";
import { parseComparison, readComparison } from "../src/comparison";
import { counts, semanticExample } from "./semantic-example";

test("semantic inventories include withheld evidence and declared missing history", () => {
  const fixture = semanticExample();
  expect(parseComparison(fixture).rows).toHaveLength(6);
  fixture.reference = "shipped";
  fixture.evidence.reference = { source: null, edges: {} };
  for (const row of fixture.rows) row.reference.witness = null;
  expect(parseComparison(fixture).rows[1].reference.rank).toEqual(1);
  fixture.evidence.reference.source = "http-dispatch-v1";
  expect(() => parseComparison(fixture)).toThrow();
});

test("supplemental module-scope archives belong only to their recorded engines", () => {
  const input = semanticExample();
  input.evidence.reference.source = "module-scope-v1";
  for (const engine of ["scope", "http", "shipped"]) {
    input.reference = engine;
    expect(parseComparison(input).reference).toBe(engine);
  }
  for (const engine of ["async", "policy", "combined"]) {
    input.reference = engine;
    expect(() => parseComparison(input)).toThrow();
  }
  input.reference = "shipped";
  input.evidence.reference.source = "semantic-flow-v1";
  expect(() => parseComparison(input)).toThrow();
  input.population = "general";
  expect(parseComparison(input).reference).toBe("shipped");
});

test("file imports check the digest even when a forged ID agrees everywhere", async () => {
  const input = semanticExample();
  const edges = input.evidence.candidate.edges;
  const ids = input.rows[0].candidate.witness!.evidence_edges;
  const invalid = "f".repeat(64);
  edges[invalid] = edges[ids[0]];
  delete edges[ids[0]];
  ids[0] = invalid;
  const file = new File([JSON.stringify(input)], "forged.json");
  await expect(readComparison(file)).rejects.toThrow("edge identity");
});

test("reject contradictory comparisons before they are shown", () => {
  const input = semanticExample();
  const mutate: ((fixture: typeof input) => void)[] = [
    (f) => Object.assign(f, { cases: {} }),
    (f) => (f.version = "semantic-comparison-v9"),
    (f) => (f.review = "approved"),
    (f) => (f.pool = "unseen"),
    (f) => (f.reference = "guess"),
    (f) => (f.reference = f.candidate),
    (f) => f.rows.push(f.rows[0]),
    (f) => (f.rows[0].label = "verified"),
    (f) => (f.rows[0].candidate.rank = 10),
    (f) => (f.rows[1].candidate.rank = 1),
    (f) => (f.rows[1].candidate.rank = 1.5),
    (f) => (f.rows[1].direct = true),
    (f) => (f.rows[0].status = "remains"),
    (f) => (f.budget = "1"),
    (f) => (f.budget_scores.candidate["5"].affected = 0),
    (f) => (f.budget_scores.reference.all.unused = 2),
    (f) => (f.budget_scores.candidate.all.uncertain = 0),
    (f) => (f.budget_scores.candidate.all.unclassified = 1),
    (f) => (f.provenance.head = "ff"),
    (f) => (f.provenance.files["demo/checkout.py"].base = 10),
    (f) =>
      Object.assign(f.provenance.files, {
        "../invalid.py": { base: 5, head: 8 },
      }),
    (f) => (f.evidence.reference.source = null),
    (f) => (f.evidence.reference.source = "unknown"),
    (f) => (f.rows[0].candidate.witness = null),
    (f) => (f.rows[2].candidate.withheld = null),
    (f) => (f.rows[2].candidate.rank = 4),
    (f) => (f.rows[0].candidate.withheld = f.rows[0].candidate.witness),
    (f) => (f.rows[0].candidate.decision!.action = "remove"),
    (f) => (f.rows[0].candidate.decision!.reason = "x".repeat(2049)),
    (f) => (f.rows[0].candidate.decision!.operations.base.operation[1] = 14),
    (f) =>
      (f.rows[0].candidate.decision!.operations.head.operation[0] = "other.py"),
    (f) => (f.rows[0].candidate.witness!.path_revision = "mixed"),
    (f) => (f.rows[0].candidate.witness!.reason = "Test itself changed"),
    (f) =>
      (f.rows[0].candidate.witness!.evidence_path[1] =
        "demo/checkout.py::missing"),
    (f) => (f.rows[0].candidate.witness!.evidence_edges = []),
    (f) => (f.evidence.candidate.edges = {}),
    (f) => (f.targets = {}),
    (f) => (Object.values(f.targets)[0].base = [10, 9]),
    (f) => (Object.values(f.targets)[0].head = [1, 1]),
    (f) => {
      const id = f.rows[2].candidate.withheld!.evidence_edges[0];
      f.evidence.candidate.edges[id][3].push([7, 7, 10, 13]);
    },
    (f) => (Object.values(f.evidence.candidate.edges)[0][3] = []),
    (f) => (Object.values(f.evidence.candidate.edges)[0][4] = [[1, 0, 10, 17]]),
    (f) =>
      (Object.values(f.evidence.candidate.edges)[0][4] = Array(257).fill([
        1, 2, 15, 16,
      ])),
    (f) => {
      const e = f.evidence.reference.edges;
      const id = f.rows[1].reference.witness!.evidence_edges[0];
      const reused = f.rows[0].candidate.witness!.evidence_edges[0];
      e[reused] = e[id];
      delete e[id];
      f.rows[1].reference.witness!.evidence_edges[0] = reused;
    },
  ];
  for (const change of mutate) {
    const fixture = structuredClone(input);
    change(fixture);
    expect(() => parseComparison(fixture), String(change)).toThrow();
  }
});

test("empty, identical and all-uncertain comparisons keep undefined ratios honest", () => {
  expect(parseComparison(semanticExample(0)).rows).toHaveLength(0);
  const data = semanticExample();
  data.reference = data.candidate;
  data.evidence.reference = structuredClone(data.evidence.candidate);
  for (const row of data.rows) {
    row.label = "uncertain";
    row.reference = structuredClone(row.candidate);
    row.status = row.candidate.rank ? "remains" : "outside";
  }
  data.budget_scores = counts(data.rows);
  expect(parseComparison(data).candidate_scores.affected_picks).toHaveLength(0);
  data.rows[0].reference.decision!.reason = "different";
  expect(() => parseComparison(data)).toThrow();
});

test("enforce the row, path and actual byte boundaries including valid 8 MiB", async () => {
  const data = semanticExample(10000);
  const json = JSON.stringify(data);
  const byteLimit = 8 * 1024 * 1024;
  const bytes = Buffer.from(json);
  const atLimit = new File(
    [bytes, " ".repeat(byteLimit - bytes.length)],
    "exact.json",
  );
  expect((await readComparison(atLimit)).rows).toHaveLength(10000);
  await expect(
    readComparison(new File([atLimit, " "], "large.json")),
  ).rejects.toThrow("8 MiB");
  expect(() => parseComparison(semanticExample(10001))).toThrow();
  expect(parseComparison(semanticExample(1, 128)).rows).toHaveLength(1);
  expect(() => parseComparison(semanticExample(1, 129))).toThrow();
});
