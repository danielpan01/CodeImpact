// Small authored receipt for UI tests. No observed project results.
export function exampleComparison() {
  const first = "test_orders.py::test_standard";
  const second = "test_orders.py::test_discount";
  const missed = "test_orders.py::test_late";
  const edgeId = (test: string) => (test === first ? "c" : "a").repeat(64);
  const location = (line: number) => ({
    text: "Calls discount",
    location: { path: "test_orders.py", line, end_line: line },
    target_location: { path: "orders.py", line, end_line: line + 1 },
  });
  const witness = (test: string, rank: number) => ({
    rank,
    witness: {
      symbol: test,
      reason: "Resolved call path",
      kind: "resolved",
      distance: 1,
      score: 90,
      path_revision: "both",
      evidence_path: [test, "orders.py::discount"],
      evidence_edges: [edgeId(test)],
    },
    operations: {
      base: { discount: ["orders.py", 1, 2] },
      head: { discount: ["orders.py", 3, 4] },
    },
    edges: [
      {
        id: edgeId(test),
        source: test,
        target: "orders.py::discount",
        kind: "call",
        revision: "both",
        before: [location(1)],
        after: [location(3)],
      },
    ],
    missing_proof: null,
    exit_reason: null,
  });
  const none = {
    rank: null,
    witness: null,
    operations: { base: {}, head: {} },
    edges: [],
    missing_proof: null,
    exit_reason: null,
  };
  return {
    version: "impact-comparison-v1",
    review: "draft",
    case: "discount",
    repository: "demo/orders",
    pool: "unchanged",
    budget: "1",
    reference: "shipped",
    candidate: "combined",
    reference_scores: {
      picks: [first],
      affected_picks: [] as string[],
      unnecessary_picks: [first],
      missed_affected: [second, missed],
      uncertain_picks: [],
      unclassified_picks: [],
      unused_slots: 0,
      precision: { numerator: 0, denominator: 1, value: 0 },
      recall: { numerator: 0, denominator: 2, value: 0 },
    },
    candidate_scores: {
      picks: [second],
      affected_picks: [second],
      unnecessary_picks: [] as string[],
      missed_affected: [missed],
      uncertain_picks: [],
      unclassified_picks: [],
      unused_slots: 0,
      precision: { numerator: 1, denominator: 1, value: 1 },
      recall: { numerator: 1, denominator: 2, value: 0.5 },
    },
    rows: [
      {
        test: second,
        label: "affected",
        status: "enters",
        reference: none,
        candidate: witness(second, 1),
      },
      {
        test: first,
        label: "unaffected",
        status: "exits",
        reference: witness(first, 1),
        candidate: witness(first, 2),
      },
      {
        test: missed,
        label: "affected",
        status: "outside",
        reference: none,
        candidate: none,
      },
    ],
  };
}
