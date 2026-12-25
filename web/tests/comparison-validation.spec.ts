import { test, expect } from "@playwright/test";
import { parseComparison, readComparison } from "../src/comparison";
import { exampleComparison } from "./comparison-example";

test("check receipt metadata, rank order, label counts, ranges and witness paths", () => {
  const fixture = exampleComparison();
  const row = fixture.rows[0];
  const w = row.candidate.witness!;
  const edge = row.candidate.edges[0];
  const invalid = [
    {},
    null,
    [],
    { ...fixture, version: "1" },
    { ...fixture, pool: "arbitrary" },
    { ...fixture, budget: "2" },
    { ...fixture, review: "published" },
    { ...fixture, candidate: "bogus" },
    { ...fixture, candidate: fixture.reference },
    { ...fixture, rows: [...fixture.rows, row] },
    { ...fixture, rows: fixture.rows.slice(0, 2) },
    { ...fixture, rows: Array(10001).fill(row) },
    ...[
      { status: "exits" },
      { test: "not-a-test" },
      { label: null },
      { label: "bad" },
      { label: "uncertain" },
      ...[
        { rank: 2 },
        { rank: null },
        { witness: null },
        { edges: [] },
        { missing_proof: ["malformed"] },
        {
          operations: {
            base: {},
            head: { direct_edit: ["test_orders.py", 2, 3] },
          },
        },
        { operations: { base: {}, head: { lookup: ["../orders.py", 2, 3] } } },
        ...[
          { before: [] },
          { source: edge.target, target: edge.source },
          { id: "d".repeat(64) },
          { kind: "module" },
          { kind: "invalid" },
          { before: [{ ...edge.before[0], text: false }] },
          {
            after: [
              {
                ...edge.after[0],
                location: { path: "orders.py", line: 4, end_line: 2 },
              },
            ],
          },
        ].map((patch) => ({ edges: [{ ...edge, ...patch }] })),
        { operations: { base: {}, head: { discount: ["orders.py", 2, 1] } } },
        ...[
          { distance: 9 },
          { symbol: "orders.py::foo" },
          { evidence_path: [row.test, row.test] },
          { evidence_edges: [] },
          { kind: "resolved", reason: "Confident this test fails" },
          { kind: "conservative" },
          { kind: "direct", reason: "Test itself changed" },
          { kind: "mixed", path_revision: "mixed" },
          { score: 0 },
          { score: 101 },
          { path_revision: "tomorrow" },
        ].map((patch) => ({ witness: { ...w, ...patch } })),
      ].map((patch) => ({ candidate: { ...row.candidate, ...patch } })),
    ].map((patch) => ({
      ...fixture,
      rows: [{ ...row, ...patch }, ...fixture.rows.slice(1)],
    })),
    ...[
      { picks: [] },
      { missed_affected: [] },
      { uncertain_picks: [row.test] },
      { unused_slots: 1 },
      { precision: { numerator: 0, denominator: 1, value: 0 } },
    ].map((patch) => ({
      ...fixture,
      candidate_scores: { ...fixture.candidate_scores, ...patch },
    })),
  ];
  for (const value of invalid) expect(() => parseComparison(value)).toThrow();
  expect(parseComparison(fixture).rows[0].candidate.rank).toBe(1);
});

test("mixed paths need multiple edges, direct test edits have none", () => {
  const fixture = exampleComparison();
  const row = fixture.rows[0];
  const w = row.candidate.witness!;
  Object.assign(w, {
    kind: "mixed",
    path_revision: "mixed",
    evidence_edges: [...w.evidence_edges, "b".repeat(64)],
    evidence_path: [row.test, "orders.py::wrapper", w.evidence_path[1]],
    distance: 2,
  });
  const edge = row.candidate.edges[0];
  const wrapper = { path: "orders.py", line: 10, end_line: 11 };
  Object.assign(row.candidate, {
    edges: [
      {
        ...edge,
        target: w.evidence_path[1],
        revision: "before",
        before: [{ ...edge.before[0], target_location: wrapper }],
        after: [],
      },
      {
        ...edge,
        id: w.evidence_edges[1],
        source: w.evidence_path[1],
        revision: "after",
        before: [],
        after: [{ ...edge.after[0], location: wrapper }],
      },
    ],
  });
  expect(parseComparison(fixture).rows[0].test).toBe(row.test);
  Object.assign(w, {
    kind: "direct",
    reason: "Test itself changed",
    path_revision: "after",
    evidence_edges: [],
    evidence_path: [row.test],
    distance: 0,
  });
  row.candidate.edges = [];
  expect(() => parseComparison(fixture)).toThrow("unchanged");
  fixture.pool = "whole_head";
  expect(() => parseComparison(fixture)).toThrow("direct edit");
  row.reference = row.candidate;
  row.status = "remains";
  fixture.rows[1].reference = fixture.rows[1].candidate;
  fixture.rows[1].status = "outside";
  fixture.reference_scores = fixture.candidate_scores;
  expect(parseComparison(fixture).rows[0].test).toBe(row.test);
});

test("stable edge IDs and deterministic engines cannot disagree within one comparison", () => {
  const receipt = exampleComparison();
  const first = receipt.rows[0].candidate;
  const second = receipt.rows[1].candidate;
  first.edges[0].id = second.edges[0].id;
  first.witness!.evidence_edges[0] = second.edges[0].id;
  expect(() => parseComparison(receipt)).toThrow("edge identity");

  const identity = exampleComparison();
  identity.reference = identity.candidate;
  identity.reference_scores = identity.candidate_scores;
  for (const row of identity.rows) {
    row.reference = structuredClone(row.candidate);
    row.status = row.candidate.rank === 1 ? "remains" : "outside";
  }
  expect(parseComparison(identity).rows).toHaveLength(3);
  identity.rows[0].reference.witness!.score += 1;
  expect(() => parseComparison(identity)).toThrow("same engine");
});

test("oversize comparison rejected before reading, invalid UTF-8 fails", async () => {
  const file = new File([], "empty");
  Object.defineProperty(file, "size", { value: 8 * 1024 * 1024 + 1 });
  await expect(readComparison(file)).rejects.toThrow("8 MiB");
  await expect(
    readComparison(new File([new Uint8Array([255])], "bad")),
  ).rejects.toThrow("JSON");
});
