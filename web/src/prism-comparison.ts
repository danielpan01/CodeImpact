// A Prism file appends verified recoveries to a complete Horizon order and
// removes tests only when the earlier two-sided witness can be preserved.
import {
  detail,
  parseSites,
  project,
  type AtlasProof,
  type Scenario,
  type Step,
} from "./atlas-comparison";
import {
  member,
  record,
  requireValid as check,
  sameData,
  totals,
  type Comparison,
} from "./comparison-rules";
import { parseHorizon } from "./horizon-comparison";
import {
  compareIdentifiers,
  projectionHash,
  verifyLifecycle,
} from "./lifecycle-comparison";
import { keys, locations } from "./semantic-comparison";
import { reviewLimits } from "./test-review";
import pins from "./prism-index.json" with { type: "json" };
import stops from "./prism-stops.json" with { type: "json" };

const contracts: Record<string, Scenario[][]> = {
  prefix: [[]],
  session: [["http-session-v1"], ["async-loop-v1", "http-session-v1"]],
  table: [["pandas-columns-v1"], ["numpy-range-v1", "pandas-columns-v1"]],
  script: [["python-script-v1"]],
  console: [["posix-pipe-v1", "project-script-v1", "pytest-param-v1"]],
  "closed-call": [[]],
};

// The browser verifies the shape and attribution of the recorded events.
// Reconstructing the actual arguments and control flow requires offline replay.
function checkSteps(test: string, kind: string, steps: Step[]) {
  const phases = steps.map((step) => step.phase);
  if (kind === "closed-call") {
    const bypass = steps.at(-2)!;
    check(
      phases[1] === "import" &&
        bypass.phase === "bypass" &&
        bypass.symbol === test &&
        sameData(bypass.site, steps[0].site) &&
        !phases.slice(0, -2).includes("bypass"),
      "Prism bypass",
    );
  } else {
    check(phases.includes("invocation"), "missing invocation");
    if (kind === "console")
      check(
        sameData(phases.slice(1, 5), [
          "fixture",
          "return",
          "invocation",
          "activation",
        ]),
        "fixture delivery",
      );
    if (kind === "script")
      check(
        sameData(phases.slice(1, 5), [
          "binding",
          "prerequisite",
          "invocation",
          "activation",
        ]),
        "script binding",
      );
    if (kind === "session" || kind === "table")
      check(phases.includes("constructor"), "missing construction");
  }
}

export function parsePrism(input: Record<string, unknown>): Comparison {
  const d = input.study;
  check(
    record(d) &&
      keys(d, [
        "candidate",
        "prior",
        "proofs",
        "order",
        "definitions",
        "targets",
      ]) &&
      member(["source", "combined"], d.candidate) &&
      member(["whole_head", "unchanged"], input.pool) &&
      member([...reviewLimits, "all"], input.budget) &&
      record(d.prior) &&
      d.prior.candidate === d.candidate &&
      record(d.prior.atlas) &&
      record(d.prior.atlas.provenance) &&
      record(d.proofs) &&
      Array.isArray(d.order),
    "Prism metadata",
  );
  const prior = parseHorizon({
    ...input,
    study: d.prior,
    budget: "all",
    pool: "whole_head",
  });
  const sites = parseSites(d, locations(d.prior.atlas.provenance));
  const tests = new Map(prior.rows.map((row) => [row.test, row]));
  // The installed diagnostic table uses whole-head ID order, independently
  // of both rank orders and of any filtering in the current review.
  const ids = Array.from(tests.keys()).sort(compareIdentifiers);
  const local: Record<string, number[]> = stops.cases;
  check(
    Object.hasOwn(local, prior.case) && local[prior.case].length === ids.length,
    "Prism search inventory",
  );
  const reasons = new Map(
    ids.map((id, i) => [id, stops.messages[local[prior.case][i]]]),
  );
  const proofs = new Map<string, AtlasProof>();
  const additions: string[] = [];
  for (const [id, raw] of Object.entries(d.proofs)) {
    const row = tests.get(id);
    check(
      row &&
        !row.direct &&
        record(raw) &&
        typeof raw.kind === "string" &&
        Object.hasOwn(contracts, raw.kind),
      "Prism decision",
    );
    const assumptions = contracts[raw.kind].find((mode) =>
      sameData(mode, raw.assumptions),
    );
    check(
      assumptions && (!assumptions.length || d.candidate === "combined"),
      "Prism scenario",
    );
    if (raw.kind === "closed-call") {
      check(
        raw.action === "exclude" &&
          row.candidate.rank &&
          row.candidate.witness?.path_revision === "both",
        "Prism withdrawal",
      );
    } else {
      check(
        raw.action === "add" && row.candidate.rank === null,
        "Prism recovery",
      );
      additions.push(id);
    }
    // Validate these conditions here. Older formats still accept only their
    // own scenarios when checking the common bilateral source tables.
    const proof = sites.proof(id, { ...raw, assumptions: [] }, false)!;
    proof.assumptions = [...assumptions];
    checkSteps(id, proof.kind, proof.base!);
    checkSteps(id, proof.kind, proof.head!);
    proofs.set(id, proof);
  }
  sites.complete();
  const order = prior.candidate_scores.picks
    .filter((id) => !proofs.has(id))
    .concat(additions.sort(compareIdentifiers));
  check(sameData(order, d.order), "Prism selection order");
  const ranks = new Map(order.map((id, i) => [id, i + 1]));
  const rows = prior.rows.map((row) => {
    const candidate = detail(
      row.candidate,
      ranks.get(row.test) ?? null,
      proofs.get(row.test) ?? null,
      sites,
    );
    const stop = reasons.get(row.test);
    if (stop && !candidate.atlas) candidate.missing_proof = `Prism · ${stop}`;
    return { ...row, reference: row.candidate, candidate };
  });
  const subset = project(rows, input.pool, input.budget);
  const empty = !subset.some((r) => !r.direct && r.candidate.rank);
  const coverage =
    d.candidate === "source"
      ? "No unchanged test has a source-only recommendation. Inspect the combined comparison for conditional paths."
      : prior.rows.some((r) => !r.direct && r.candidate.rank)
        ? "Inspect the removed tests and the original Horizon paths."
        : (prior.experiment?.coverage ??
          "Inspect the unresolved prerequisites for each test.");
  return {
    ...prior,
    reference: "horizon",
    candidate: d.candidate,
    rows: subset,
    budget: input.budget,
    pool: input.pool,
    reference_scores: totals(subset, "reference", input.budget),
    candidate_scores: totals(subset, "candidate", input.budget),
    experiment: {
      ...prior.experiment!,
      horizon: false,
      prism: true,
      coverage: empty ? coverage : null,
      questions: empty ? prior.experiment?.questions : [],
      origins: { reference: "horizon-v1", candidate: "prism-v1" },
    },
  };
}

export async function verifyPrism(
  raw: Record<string, unknown>,
  result: Comparison,
) {
  await verifyLifecycle(raw);
  const index: Record<string, Record<string, string>> = pins;
  check(
    record(raw.study) &&
      Object.hasOwn(index, result.case) &&
      index[result.case][result.candidate] ===
        (await projectionHash(raw.study)),
    "Prism study identity",
  );
}
