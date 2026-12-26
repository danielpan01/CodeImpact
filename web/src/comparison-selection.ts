import { atBudget, type Budget, type ComparisonRow } from "./comparison";
import { statusAt } from "./comparison-rules";

export const filters = {
  all: "All tests",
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
  evidence: "Evidence changed",
  unclassified: "Candidate unclassified",
};
export type Filter = keyof typeof filters;

// A null rank means absent from the complete order, even when inspecting a cutoff.
export function selection(row: ComparisonRow, budget: Budget) {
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
    !!a.witness &&
    !!b.witness &&
    (a.witness.reason !== b.witness.reason ||
      a.witness.path_revision !== b.witness.path_revision ||
      a.witness.evidence_path.length !== b.witness.evidence_path.length ||
      a.witness.evidence_edges.some(
        (id, i) => id !== b.witness!.evidence_edges[i],
      ));
  const matches: Record<Filter, boolean> = {
    all: true,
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
