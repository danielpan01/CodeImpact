import { parseMeridian, verifyMeridian } from "./meridian-comparison";
import { parsePrism, verifyPrism } from "./prism-comparison";
import { parseHorizon, verifyHorizon } from "./horizon-comparison";
import { parseAtlas, verifyAtlas } from "./atlas-comparison";
import { verifyLifecycle } from "./lifecycle-comparison";
import type { DependencyEdge } from "./types";
import { reviewLimits } from "./test-review";
import { parseSemantic, verifyIdentities } from "./semantic-comparison";
import {
  checkDetail,
  checkPath,
  requireValid,
  record,
  sameData,
  symbol,
  text,
  member,
  engines,
  maxRows,
  labels,
  type Side,
  type Comparison,
  type ComparisonRow,
  type Scores,
} from "./comparison-rules";
export type {
  Comparison,
  ComparisonDetail,
  ComparisonRow,
  Side,
  Scores,
  Budget,
} from "./comparison-rules";
export { sides, atBudget, totals } from "./comparison-rules";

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
  if (record(input) && input.version === "meridian-comparison-v1")
    return parseMeridian(input);
  if (record(input) && input.version === "prism-comparison-v1")
    return parsePrism(input);
  if (record(input) && input.version === "horizon-comparison-v1")
    return parseHorizon(input);
  if (record(input) && input.version === "atlas-comparison-v1")
    return parseAtlas(input);
  if (
    record(input) &&
    (input.version === "semantic-comparison-v1" ||
      input.version === "lifecycle-comparison-v1")
  )
    return parseSemantic(input);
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
    // Additional fields on historic v1 receipts do not opt into the semantic contract.
    const legacy = ({
      rank,
      witness,
      edges,
      operations,
      exit_reason,
      missing_proof,
    }: typeof reference) => ({
      rank,
      witness,
      edges,
      operations,
      exit_reason,
      missing_proof,
    });
    rows.push({
      test: item.test,
      label: item.label,
      status,
      reference: legacy(reference),
      candidate: legacy(candidate),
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
  const result = parseComparison(value);
  if (result.experiment?.lifecycle && record(value))
    await verifyLifecycle(value);
  if (result.experiment?.meridian && record(value))
    await verifyMeridian(value, result);
  else if (result.experiment?.prism && record(value))
    await verifyPrism(value, result);
  else if (result.experiment?.horizon && record(value))
    await verifyHorizon(value, result);
  else if (result.experiment?.atlas && record(value))
    await verifyAtlas(value, result);
  if (result.experiment) await verifyIdentities(result);
  return result;
}
