import type { DependencyEdge, Recommendation } from "./types";
import { checkEvidencePath, isDependencyEdge } from "./saved-report";
import { explanationCategory, reviewLimits } from "./test-review";

// This is a display projection of the CLI receipt. Never mount arbitrary JSON
// as a Report or use evaluation labels to annotate the analysis workspace.
export const engines = [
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
export const labels = [
  "affected",
  "unaffected",
  "uncertain",
  "unclassified",
] as const;
export const maxRows = 10_000;
const maxPath = 128;
export const sides = ["reference", "candidate"] as const;
export type Side = (typeof sides)[number];

export type Location = [string, number, number];
export type Budget = "all" | (typeof reviewLimits)[number];
export type Decision = {
  action: "add" | "remove" | "upgrade" | "retain" | "diagnostic";
  kind: string;
  reason: string;
};
export type ComparisonDetail = {
  rank: number | null;
  witness: Recommendation | null;
  exit_reason: string | null;
  missing_proof: string | null;
  edges: DependencyEdge[];
  operations: Record<"base" | "head", Record<string, Location>>;
  atlas?: import("./atlas-comparison").AtlasProof;
  routes?: import("./horizon-comparison").Routes;
  scenario?: import("./atlas-comparison").InheritedScenario;
  lifecycle?: import("./lifecycle-comparison").Trace;
  unavailable?: boolean;
  inherited?: boolean;
  withheld?: Recommendation | null;
  decision?: Decision | null;
  target?: Partial<Record<"base" | "head", Location>>;
};
export type Scores = {
  picks: string[];
  affected_picks: string[];
  missed_affected: string[];
};
export type ComparisonRow = Record<Side, ComparisonDetail> & {
  test: string;
  direct?: boolean;
  rationale?: string | null;
  label: (typeof labels)[number];
  status: "enters" | "remains" | "exits" | "outside";
};
export type Comparison = Record<Side, string> & {
  case: string;
  repository: string;
  pool: "whole_head" | "unchanged";
  budget: Budget;
  rows: ComparisonRow[];
  reference_scores: Scores;
  candidate_scores: Scores;
  experiment?: {
    population: string;
    lifecycle?: boolean;
    atlas?: boolean;
    horizon?: boolean;
    meridian?: boolean;
    prism?: boolean;
    questions?: import("./atlas-comparison").Step[];
    coverage?: string | null;
    inputs_sha256: string;
    base: string;
    head: string;
    origins: Record<Side, string | null>;
  };
};

export function atBudget(rank: number | null, budget: Budget) {
  return rank !== null && (budget === "all" || rank <= Number(budget));
}

export function statusAt(
  row: Pick<ComparisonRow, Side>,
  budget: Budget,
): ComparisonRow["status"] {
  const left = atBudget(row.reference.rank, budget);
  return atBudget(row.candidate.rank, budget)
    ? left
      ? "remains"
      : "enters"
    : left
      ? "exits"
      : "outside";
}

export function totals(rows: ComparisonRow[], side: Side, budget: Budget) {
  const picks: string[] = [];
  const affected_picks: string[] = [];
  const missed_affected: string[] = [];
  const labels = { affected: 0, unaffected: 0, uncertain: 0, unclassified: 0 };
  for (const row of rows) {
    const rank = row[side].rank;
    if (rank !== null && atBudget(rank, budget)) {
      picks[rank - 1] = row.test;
      labels[row.label]++;
      if (row.label === "affected") affected_picks.push(row.test);
    } else if (row.label === "affected") missed_affected.push(row.test);
  }
  return {
    picks,
    affected_picks,
    missed_affected,
    counts: {
      picked: picks.length,
      ...labels,
      missed: missed_affected.length,
      unused: budget === "all" ? 0 : Number(budget) - picks.length,
    },
  };
}

export function requireValid(ok: unknown, field: string): asserts ok {
  if (!ok)
    throw new Error(
      "Invalid comparison " +
        field +
        ". Export a new comparison and try again.",
    );
}
export function record(v: unknown): v is Record<string, unknown> {
  return !!v && typeof v === "object" && !Array.isArray(v);
}
// A comparison of an engine with itself must reproduce both sides exactly.
// Ignore object key order and bound recursion even for extra receipt fields.
export function sameData(a: unknown, b: unknown, depth = 0): boolean {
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
export function text(v: unknown): v is string {
  return (
    typeof v === "string" &&
    v.length <= 2048 &&
    v.trim().length > 0 &&
    !/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/.test(v)
  );
}
export function pythonFile(v: unknown): v is string {
  return (
    text(v) &&
    v.endsWith(".py") &&
    !/[\\:]/.test(v) &&
    v.split("/").every((part) => !["", ".", ".."].includes(part))
  );
}
export function symbol(v: unknown): v is string {
  if (!text(v)) return false;
  const parts = v.split("::");
  return parts.length === 2 && pythonFile(parts[0]) && text(parts[1]);
}
export function positive(v: unknown): v is number {
  return typeof v === "number" && Number.isSafeInteger(v) && v > 0;
}
export function member<const T extends string>(
  values: readonly T[],
  v: unknown,
): v is T {
  return values.some((value) => value === v);
}
export function checkDetail(
  id: string,
  d: unknown,
  mode: "ordinary" | "withheld" | "unavailable" = "ordinary",
): asserts d is ComparisonDetail {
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
    requireValid(
      (d.rank === null || (mode === "unavailable" && positive(d.rank))) &&
        !d.edges.length,
      "missing recommendation",
    );
    return;
  }
  const w = d.witness;
  requireValid(
    record(w) &&
      (mode === "withheld" ? d.rank === null : positive(d.rank)) &&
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

export function checkPath(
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
