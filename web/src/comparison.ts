import type { DependencyEdge, Recommendation } from "./types";
import { checkEvidencePath, isDependencyEdge } from "./saved-report";
import { explanationCategory, reviewLimits } from "./test-review";

// This is a display projection of the CLI receipt. Never mount arbitrary JSON
// as a Report or use evaluation labels to annotate the analysis workspace.
const engines = [
  "shipped",
  "async",
  "policy",
  "transfer",
  "constructor",
  "response",
  "exits",
  "dependency",
  "ranking",
  "combined",
] as const;
const labels = ["affected", "unaffected", "uncertain", "unclassified"] as const;
const maxRows = 10_000;
const maxPath = 128;
const sides = ["reference", "candidate"] as const;
type Side = (typeof sides)[number];

type Location = [string, number, number];
export type ComparisonDetail = {
  rank: number | null;
  witness: Recommendation | null;
  exit_reason: string | null;
  missing_proof: string | null;
  edges: DependencyEdge[];
  operations: Record<"base" | "head", Record<string, Location>>;
};
type Scores = {
  picks: string[];
  affected_picks: string[];
  missed_affected: string[];
};
export type ComparisonRow = Record<Side, ComparisonDetail> & {
  test: string;
  label: (typeof labels)[number];
  status: "enters" | "remains" | "exits" | "outside";
};
export type Comparison = Record<Side, string> & {
  case: string;
  repository: string;
  pool: "whole_head" | "unchanged";
  budget: "all" | (typeof reviewLimits)[number];
  rows: ComparisonRow[];
  reference_scores: Scores;
  candidate_scores: Scores;
};

function requireValid(ok: unknown, field: string): asserts ok {
  if (!ok)
    throw new Error(
      "Invalid comparison " +
        field +
        ". Choose a fresh compare-impact JSON file.",
    );
}
function record(v: unknown): v is Record<string, unknown> {
  return !!v && typeof v === "object" && !Array.isArray(v);
}
// A comparison of an engine with itself must reproduce both sides exactly.
// Ignore object key order and bound recursion even for extra receipt fields.
function sameData(a: unknown, b: unknown, depth = 0): boolean {
  if (a === b) return true;
  if (depth >= 64) return false;
  if (Array.isArray(a))
    return (
      Array.isArray(b) &&
      a.length === b.length &&
      a.every((v, i) => sameData(v, b[i], depth + 1))
    );
  return (
    record(a) &&
    record(b) &&
    Object.keys(a).length === Object.keys(b).length &&
    Object.entries(a).every(
      ([k, v]) => Object.hasOwn(b, k) && sameData(v, b[k], depth + 1),
    )
  );
}
function text(v: unknown): v is string {
  return (
    typeof v === "string" &&
    v.length <= 2048 &&
    v.trim().length > 0 &&
    !/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(v)
  );
}
function pythonFile(v: unknown): v is string {
  return (
    text(v) &&
    v.endsWith(".py") &&
    !/[\\:]/.test(v) &&
    v.split("/").every((part) => !["", ".", ".."].includes(part))
  );
}
function symbol(v: unknown): v is string {
  if (!text(v)) return false;
  const parts = v.split("::");
  return parts.length === 2 && pythonFile(parts[0]) && text(parts[1]);
}
function positive(v: unknown): v is number {
  return typeof v === "number" && Number.isSafeInteger(v) && v > 0;
}
function member<const T extends string>(
  values: readonly T[],
  v: unknown,
): v is T {
  return values.some((value) => value === v);
}
function checkDetail(id: string, d: unknown): asserts d is ComparisonDetail {
  requireValid(
    record(d) &&
      record(d.operations) &&
      Array.isArray(d.edges) &&
      (d.missing_proof === null || text(d.missing_proof)) &&
      (d.exit_reason === null || text(d.exit_reason)),
    "evidence",
  );
  for (const key of ["base", "head"]) {
    const locations = d.operations[key];
    requireValid(
      record(locations) && Object.keys(locations).length <= 64,
      key + " operations",
    );
    for (const [name, span] of Object.entries(locations)) {
      requireValid(
        text(name) &&
          Array.isArray(span) &&
          span.length === 3 &&
          pythonFile(span[0]) &&
          positive(span[1]) &&
          positive(span[2]) &&
          span[1] <= span[2] &&
          span[2] <= 200_001,
        key + " source range",
      );
    }
  }
  if (d.witness === null) {
    requireValid(d.rank === null && !d.edges.length, "missing recommendation");
    return;
  }
  const w = d.witness;
  requireValid(
    record(w) &&
      positive(d.rank) &&
      w.symbol === id &&
      text(w.reason) &&
      positive(w.score) &&
      w.score <= 100 &&
      member(["before", "after", "both", "mixed"], w.path_revision),
    "rank or witness",
  );
  const path = w.evidence_path,
    edges = w.evidence_edges;
  requireValid(
    Array.isArray(path) &&
      path.length <= maxPath &&
      path[0] === id &&
      path.every(symbol) &&
      new Set(path).size === path.length &&
      path.length - 1 === w.distance &&
      Array.isArray(edges) &&
      edges.length === w.distance &&
      edges.every(
        (edge) => typeof edge === "string" && /^[0-9a-f]{64}$/.test(edge),
      ) &&
      new Set(edges).size === edges.length,
    "evidence path",
  );
  // Mirror witness_kind in scripts/evaluate_fixed_budget.py.
  const category = explanationCategory(w.reason);
  const mixed = w.path_revision === "mixed";
  const kind = mixed
    ? "mixed"
    : category === "changed"
      ? "direct"
      : category === "conservative"
        ? "conservative"
        : "resolved";
  requireValid(
    d.edges.length === edges.length && w.kind === kind,
    "evidence kind or reason",
  );
  for (const [i, edge] of d.edges.entries()) {
    requireValid(
      isDependencyEdge(edge, "comparison edge") &&
        edge.id === edges[i] &&
        !!edge.before.length === (edge.revision !== "after") &&
        !!edge.after.length === (edge.revision !== "before"),
      "edge ID or revision",
    );
    for (const locations of [edge.before, edge.after]) {
      requireValid(locations.length <= 256, "edge locations");
      for (const { text: note, location, target_location } of locations) {
        requireValid(
          text(note) &&
            location.path === edge.source.split("::")[0] &&
            target_location.path === edge.target.split("::")[0] &&
            [location, target_location].every(
              (loc) => loc.line <= loc.end_line && loc.end_line <= 200_001,
            ),
          "edge source range",
        );
      }
    }
  }
}

function checkPath(
  { witness, edges, operations }: ComparisonDetail,
  identities: Map<string, DependencyEdge>,
) {
  for (const edge of edges) {
    const prior = identities.get(edge.id);
    requireValid(
      !prior ||
        (prior.source === edge.source &&
          prior.target === edge.target &&
          prior.kind === edge.kind),
      "edge identity",
    );
    identities.set(edge.id, edge);
  }
  for (const revision of ["base", "head"] as const) {
    const edit = operations[revision].direct_edit;
    if (edit)
      requireValid(
        witness?.distance === 0 &&
          edit[0] === witness.symbol.split("::")[0] &&
          (revision === "head" || witness.path_revision === "both"),
        "direct edit range",
      );
  }
  if (witness) {
    checkEvidencePath(
      witness,
      new Map(edges.map((e) => [e.id, e])),
      witness.distance > 0 || witness.path_revision !== "after",
      !witness.evidence_path.at(-1)!.endsWith("::<module>"),
    );
  }
}

function checkScores(
  scores: unknown,
  rows: ComparisonRow[],
  side: Side,
  limit: number | null,
): asserts scores is Scores {
  requireValid(record(scores), side + " metrics");
  const ranked = rows
    .filter((row) => row[side].rank !== null)
    .sort((a, b) => a[side].rank! - b[side].rank!);
  requireValid(
    ranked.every((row, i) => row[side].rank === i + 1),
    side + " rank order",
  );
  const picks = ranked.slice(0, limit ?? ranked.length);
  const ids = picks.map((row) => row.test);
  requireValid(
    Array.isArray(scores.picks) &&
      scores.picks.length === ids.length &&
      scores.picks.every((id, i) => id === ids[i]) &&
      scores.unused_slots === (limit ?? ids.length) - ids.length,
    side + " picks",
  );
  const selected = new Set(ids);
  const missed = rows.filter(
    (row) => row.label === "affected" && !selected.has(row.test),
  );
  const group = (label: string) => picks.filter((row) => row.label === label);
  for (const [field, groupRows] of Object.entries({
    affected_picks: group("affected"),
    unnecessary_picks: group("unaffected"),
    uncertain_picks: group("uncertain"),
    unclassified_picks: group("unclassified"),
    missed_affected: missed,
  })) {
    const values = scores[field];
    const expected = new Set(groupRows.map((row) => row.test));
    requireValid(
      Array.isArray(values) &&
        values.length === expected.size &&
        values.every((id) => expected.delete(id)),
      side + " " + field,
    );
  }
  const hits = group("affected").length;
  for (const [name, denominator] of Object.entries({
    precision: hits + group("unaffected").length,
    recall: hits + missed.length,
  })) {
    const ratio = scores[name];
    requireValid(
      record(ratio) &&
        ratio.numerator === hits &&
        ratio.denominator === denominator &&
        ratio.value === (denominator ? hits / denominator : null),
      side + " " + name,
    );
  }
}

export function parseComparison(input: unknown): Comparison {
  requireValid(
    record(input) &&
      input.version === "impact-comparison-v1" &&
      input.review === "draft",
    "version or draft review",
  );
  requireValid(
    text(input.case) &&
      text(input.repository) &&
      member(engines, input.reference) &&
      member(engines, input.candidate) &&
      member(["whole_head", "unchanged"], input.pool) &&
      member([...reviewLimits, "all"], input.budget),
    "metadata",
  );
  const limit = input.budget === "all" ? null : Number(input.budget);
  requireValid(
    Array.isArray(input.rows) && input.rows.length <= maxRows,
    "test inventory",
  );
  const seen = new Set<string>();
  const identities = new Map<string, DependencyEdge>();
  const rows: ComparisonRow[] = [];
  const picked = (rank: number | null) =>
    rank !== null && (limit === null || rank <= limit);
  for (const item of input.rows as unknown[]) {
    requireValid(
      record(item) &&
        symbol(item.test) &&
        !seen.has(item.test) &&
        member(labels, item.label),
      "test ID or draft label",
    );
    seen.add(item.test);
    const { reference, candidate } = item;
    checkDetail(item.test, reference);
    checkDetail(item.test, candidate);
    checkPath(reference, identities);
    checkPath(candidate, identities);
    if (input.reference === input.candidate)
      requireValid(
        sameData(reference, candidate),
        "conflicting results from the same engine",
      );
    if (
      reference.witness?.distance === 0 ||
      candidate.witness?.distance === 0
    ) {
      requireValid(input.pool !== "unchanged", "direct edit in unchanged pool");
      requireValid(
        reference.witness?.distance === 0 &&
          candidate.witness?.distance === 0 &&
          reference.witness.path_revision === candidate.witness.path_revision,
        "direct edit mismatch",
      );
    }
    const old = picked(reference.rank),
      next = picked(candidate.rank);
    const status = next
      ? old
        ? "remains"
        : "enters"
      : old
        ? "exits"
        : "outside";
    requireValid(item.status === status, "selection status");
    rows.push({
      test: item.test,
      label: item.label,
      status,
      reference,
      candidate,
    });
  }
  checkScores(input.reference_scores, rows, "reference", limit);
  checkScores(input.candidate_scores, rows, "candidate", limit);
  return {
    case: input.case,
    repository: input.repository,
    pool: input.pool,
    budget: input.budget,
    reference: input.reference,
    candidate: input.candidate,
    rows,
    reference_scores: input.reference_scores,
    candidate_scores: input.candidate_scores,
  };
}

export async function readComparison(file: File) {
  if (file.size > 8 * 1024 * 1024)
    throw new Error("Comparison exceeds 8 MiB. Choose a smaller case.");
  let value: unknown;
  try {
    value = JSON.parse(
      new TextDecoder("utf-8", { fatal: true }).decode(
        await file.arrayBuffer(),
      ),
    );
  } catch {
    throw new Error("Choose a valid UTF-8 JSON comparison.");
  }
  return parseComparison(value);
}
