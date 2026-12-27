import { atBudget, type Budget, type ComparisonRow } from "./comparison";
import { sameData, statusAt } from "./comparison-rules";

export const filters = {
  all: "All tests",
  selected: "Selected at this budget",
  membership: "Selection changed",
  changed: "Rank changed",
  recovered: "Affected recovered",
  missed: "Candidate missed affected",
  removed: "No longer recommended",
  displaced: "Displaced by budget",
  uncertain: "Candidate uncertain",
  enters: "Entered",
  exits: "Left selection",
  remains: "Retained",
  outside: "Outside both",
  added: "New recommendations",
  unnecessary: "Removed unaffected tests",
  excess: "New unaffected picks",
  evidence: "Evidence path changed",
  decision: "Decision explanation changed",
  blocked: "Unsupported operations",
  conditional: "Conditional framework evidence",
  unclassified: "Candidate unclassified",
  noisy: "Unaffected picks",
  stronger: "Stronger evidence",
  weaker: "Weaker evidence",
  unchanged: "Same rank and evidence",
  clearer: "Prerequisite resolved",
  unknown: "All uncertain judgments",
  fallback: "Retained import fallback",
  bypass: "Recorded bypass",
};
export type Filter = keyof typeof filters;

// A null rank means absent from the complete order, even when inspecting a cutoff.
export function selection(
  row: ComparisonRow,
  budget: Budget,
  compared = new Map<string, boolean>(),
) {
  const a = row.reference,
    b = row.candidate;
  const status = statusAt(row, budget);
  const selected = atBudget(b.rank, budget);
  const affected = row.label === "affected";
  const removed = a.rank !== null && b.rank === null;
  const added = a.rank === null && b.rank !== null;
  const recovered = status === "enters" && affected;
  const displaced = status === "exits" && !removed;
  const evidence =
    (!!a.atlas !== !!b.atlas && !!a.rank && !!b.rank) ||
    (!!a.witness &&
      !!b.witness &&
      (a.witness.path_revision !== b.witness.path_revision ||
        !sameData(a.witness.evidence_path, b.witness.evidence_path) ||
        !sameData(a.target, b.target) ||
        a.edges.some((edge, i) => {
          if (edge.id !== b.edges[i]?.id) return true;
          if (!compared.has(edge.id))
            compared.set(edge.id, !sameData(edge, b.edges[i]));
          return compared.get(edge.id);
        })));
  const decision =
    !a.unavailable &&
    !b.unavailable &&
    (!sameData(a.decision, b.decision) ||
      a.missing_proof !== b.missing_proof ||
      a.exit_reason !== b.exit_reason ||
      !sameData(a.operations, b.operations) ||
      !sameData(a.lifecycle, b.lifecycle) ||
      !sameData(a.atlas, b.atlas));
  // Missing archives and absent recommendations have no evidence tier. They
  // cannot stand in for weak historical evidence or an unchanged dependency.
  const comparable = !!a.rank && !!b.rank && !a.unavailable && !b.unavailable;
  const weight = (side: ComparisonRow["candidate"]) => {
    if (side.atlas || side.lifecycle || side.witness?.distance === 0) return 3;
    if (side.witness?.reason === "Conservative module/import dependency")
      return 1;
    return 2;
  };
  const matches: Record<Filter, boolean> = {
    all: true,
    selected,
    noisy: selected && row.label === "unaffected",
    unknown: row.label === "uncertain",
    fallback:
      !!a.rank &&
      !!b.rank &&
      !b.atlas &&
      b.witness?.reason === "Conservative module/import dependency",
    bypass: b.atlas?.action === "exclude" || b.decision?.action === "remove",
    stronger: comparable && weight(b) > weight(a),
    weaker: comparable && weight(b) < weight(a),
    unchanged: comparable && a.rank === b.rank && !decision && !evidence,
    clearer:
      !a.unavailable &&
      !b.unavailable &&
      !!a.missing_proof &&
      !b.missing_proof &&
      !!b.rank,
    decision,
    unnecessary: removed && row.label === "unaffected",
    excess: status === "enters" && row.label === "unaffected",
    blocked:
      !!b.missing_proof || (b.decision?.action === "retain" && !b.lifecycle),
    conditional: [a, b].some(
      (d) =>
        !!d.scenario ||
        !!d.atlas?.assumptions.length ||
        !!d.lifecycle?.contract ||
        (d.decision?.kind === "prerequisite" && d.decision.action === "add"),
    ),
    changed: a.rank !== b.rank,
    membership: status === "enters" || status === "exits",
    remains: status === "remains",
    outside: status === "outside",
    exits: status === "exits",
    enters: status === "enters",
    recovered,
    missed: !selected && affected,
    uncertain: selected && row.label === "uncertain",
    unclassified: selected && row.label === "unclassified",
    added,
    removed,
    displaced,
    evidence,
  };
  const label = removed
    ? "No longer recommended"
    : displaced
      ? "Displaced"
      : recovered
        ? "Recovered"
        : status === "enters"
          ? "Entered"
          : status === "outside"
            ? "Outside both"
            : evidence
              ? "New path"
              : "Retained";
  return { row, matches, label, status };
}

// Re-project both pick sets before sorting. The importer keeps the original
// order and full ranks. The same compact edge may appear in thousands of rows.
export function reviewRows(rows: ComparisonRow[], budget: Budget) {
  const seen = new Map<string, boolean>();
  const items = rows.map((row) => selection(row, budget, seen));
  const rank = (item: (typeof items)[number]) =>
    item.matches.selected
      ? item.row.candidate.rank!
      : item.matches.exits
        ? 10000 + item.row.reference.rank!
        : 20001;
  return items.sort(
    (a, b) =>
      rank(a) - rank(b) ||
      (a.row.test < b.row.test ? -1 : a.row.test > b.row.test ? 1 : 0),
  );
}
