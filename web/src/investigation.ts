// UI-only projections of the exact production report. Never infer additional edges,
// runtime outcomes or affected labels here.
import type { Recommendation, Report } from "./types";
import { decisionAt, type ReviewDecisions } from "./review-plan";
import { explanationCategory } from "./test-review";

export function coverage(report: Report) {
  const removed = new Set(report.removed);
  const changed = new Set(report.changes.map((change) => change.symbol));
  const discovered = report.nodes.filter(
    (n) => n.kind === "test" && !removed.has(n.id),
  ).length;
  const definitions = report.nodes.filter(
    (n) => changed.has(n.id) && (n.kind === "function" || n.kind === "class"),
  ).length;
  const unparsed = report.source_files.filter(
    (file) =>
      file.before?.parse_status === "unparseable" ||
      file.after?.parse_status === "unparseable",
  ).length;
  const reason = !discovered
    ? "No supported tests were discovered."
    : !changed.size
      ? "No changed definitions or modules were recorded."
      : !definitions
        ? "No changed functions or classes appear in this report. Check module initialization and test edits."
        : report.recommendations.length
          ? "A recorded dependency or a test edit explains each recommendation."
          : "No supported path connects a discovered test to the change. Inspect indirect calls, plugin setup and generated tests manually.";
  return {
    discovered,
    definitions,
    unparsed,
    reason,
    files: new Set(report.changes.map((c) => c.path)).size,
  };
}

export function checklist(report: Report, test: Recommendation) {
  const checks = [
    `Inspect ${test.evidence_path.at(-1)} across the available revisions.`,
  ];
  const ids = new Set(test.evidence_edges);
  const edges = report.edges.filter((edge) => ids.has(edge.id));
  const calls = edges.filter((e) => e.kind === "call").length;
  if (calls)
    checks.push(
      `Check that the ${calls} call ${calls === 1 ? "edge leads" : "edges lead"} to the edited operation for these arguments.`,
    );
  if (edges.some((e) => e.kind === "fixture"))
    checks.push(
      "Confirm that fixture setup runs and supplies the expected value.",
    );
  if (explanationCategory(test.reason) === "conservative")
    checks.push(
      "Check import-time effects and independent execution paths before judging this fallback.",
    );
  if (test.path_revision === "mixed")
    checks.push("Check whether all steps can occur in the same revision.");
  if (test.path_revision === "before" || test.path_revision === "after")
    checks.push("Inspect the other revision for a replacement or deletion.");
  return checks;
}

export function manifest(
  report: Report,
  visible: Recommendation[],
  decisions: ReviewDecisions,
) {
  const index = new Map(report.recommendations.map((r, i) => [r.symbol, i]));
  const seen = new Set<string>();
  const tests = visible.map((test) => {
    const id = index.get(test.symbol);
    if (
      id === undefined ||
      report.recommendations[id] !== test ||
      seen.has(test.symbol) ||
      index.size !== report.recommendations.length
    )
      throw new Error("Review selection does not match this report.");
    seen.add(test.symbol);
    return {
      symbol: test.symbol,
      rank: id + 1,
      status: decisionAt(decisions, id),
    };
  });
  return {
    schema: "codeimpact-review-selection-v1",
    full_suite_required: true,
    purpose:
      "Visible recommendations for manual evidence review. IDs are CodeImpact symbols, not runnable test commands.",
    revisions: report.source
      ? { base: report.source.merge_base_sha, head: report.source.head_sha }
      : null,
    total: report.recommendations.length,
    tests,
  } as const;
}

export function sourceReferences(report: Report, test: Recommendation) {
  const edges = new Map(report.edges.map((edge) => [edge.id, edge]));
  const lines = [test.symbol];
  for (const rev of ["before", "after"] as const) {
    for (const id of test.evidence_edges) {
      const edge = edges.get(id);
      for (const item of edge?.[rev] ?? []) {
        const { path, line, end_line } = item.location;
        lines.push(
          `${rev} · ${path}:L${line}–${end_line} · ${edge!.kind} → ${edge!.target}`,
        );
      }
    }
    const changed = report.changes.find(
      (c) => c.symbol === test.evidence_path.at(-1),
    );
    const range = changed?.[rev];
    if (changed && range)
      lines.push(
        `${rev} · ${changed.path}:L${range.line}–${range.end_line} · ${changed.status} ${changed.symbol}`,
      );
  }
  return lines.join("\n");
}
