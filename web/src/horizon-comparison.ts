// The nested Atlas choices use the same reader as an Atlas export. Only the
// Horizon delta can supply new terminals, ranks and condition names.
import {
  detail,
  parseAtlas,
  parseSites,
  parseStep,
  project,
  type Scenario,
  type Step,
} from "./atlas-comparison";
import {
  member,
  record,
  requireValid as check,
  sameData,
  symbol,
  text,
  totals,
  type Comparison,
  type ComparisonDetail,
  type ComparisonRow,
} from "./comparison-rules";
import { keys, locations } from "./semantic-comparison";
import { projectionHash, verifyLifecycle } from "./lifecycle-comparison";
import { reviewLimits } from "./test-review";
import pins from "./horizon-index.json" with { type: "json" };

type Sites = ReturnType<typeof parseSites>;
type Route = { provider: string; cut: string; operations: Step[] };
export type Routes = Record<"base" | "head", Route>;

function cut(
  input: unknown,
  proof: NonNullable<ComparisonDetail["atlas"]>,
  sites: Sites,
): Routes {
  check(record(input) && keys(input, ["base", "head"]), "bilateral routes");
  const result = {} as Routes;
  for (const rev of ["base", "head"] as const) {
    const steps = proof[rev]!,
      terminal = steps.at(-1)!;
    const route = input[rev];
    check(
      record(route) &&
        keys(route, ["provider", "cut", "operations"]) &&
        symbol(route.provider) &&
        member(["guard", "binding", "postponed"], route.cut) &&
        steps.some(
          (s) =>
            s.phase === (route.cut === "postponed" ? "import" : "binding") &&
            s.symbol === route.provider,
        ) &&
        Array.isArray(route.operations) &&
        route.operations.length > 0 &&
        route.operations.length <= 64,
      "bypass provider",
    );
    const seen = new Set<string>();
    const operations = route.operations.map((raw) => {
      const step = parseStep(raw, false, true);
      check(
        step.phase === "operation" &&
          !seen.has(step.symbol) &&
          sites.targets.get(step.symbol)?.[rev],
        "bypass operation",
      );
      sites.inside(step.symbol, rev, step.site[0], step.site[2]);
      seen.add(step.symbol);
      sites.used.add(step.symbol);
      return step;
    });
    check(
      operations.some(
        (s) =>
          s.symbol === terminal.symbol &&
          sameData(s.site, terminal.site) &&
          s.snippet === terminal.snippet,
      ),
      "missing terminal",
    );
    result[rev] = { provider: route.provider, cut: route.cut, operations };
  }
  check(
    result.base.provider === result.head.provider &&
      result.base.cut === result.head.cut &&
      sameData(
        result.base.operations.map((s) => s.symbol),
        result.head.operations.map((s) => s.symbol),
      ),
    "conflicting cut",
  );
  return result;
}

function attach(
  row: ComparisonRow,
  rank: number | null,
  raw: unknown,
  sites: Sites,
  sourceOnly: boolean,
) {
  const original = row.candidate;
  if (raw === undefined) {
    check(!!original.rank === !!rank, "missing decision");
    return { ...original, rank };
  }
  check(
    record(raw) &&
      !row.direct &&
      text(raw.reason) &&
      Array.isArray(raw.assumptions) &&
      (!sourceOnly || !raw.assumptions.length),
    "conditional route",
  );
  const modes = raw.assumptions;
  if (raw.kind === "veto") {
    check(
      keys(raw, ["action", "kind", "reason", "assumptions"]) &&
        raw.action === "restore" &&
        modes.length === 0 &&
        !original.rank &&
        original.atlas?.action === "exclude" &&
        row.reference.witness &&
        rank,
      "invalid safety veto",
    );
    return {
      ...row.reference,
      rank,
      missing_proof: raw.reason,
      decision: { kind: "veto", action: "retain" as const, reason: raw.reason },
    };
  }
  const { routes, ...recorded } = raw;
  if (raw.kind === "bypass") {
    check(
      raw.action === "exclude" &&
        modes.length === 0 &&
        Object.hasOwn(raw, "routes") &&
        original.rank &&
        original.witness?.path_revision === "both" &&
        rank === null,
      "unsupported withdrawal",
    );
  } else {
    check(
      !Object.hasOwn(raw, "routes") &&
        raw.action === "add" &&
        ((raw.kind === "driver" &&
          modes.length === 1 &&
          member(["pytest-installed-v1", "pytest-nested-v1"], modes[0])) ||
          (raw.kind === "lookup" && modes.length === 0) ||
          (raw.kind === "callable" &&
            (modes.length === 0 ||
              sameData(modes, ["pydantic-v2-construction-v1"])))) &&
        !original.rank &&
        rank,
      "invalid positive decision",
    );
  }
  // Validate newer scenario names independently before sharing the historical
  // site validator. A version-1 Atlas file cannot opt in to these assumptions.
  const proof = sites.proof(row.test, { ...recorded, assumptions: [] }, false)!;
  proof.assumptions = modes as Scenario[];
  const next = detail(original, rank, proof, sites);
  if (raw.kind === "bypass") next.routes = cut(routes, proof, sites);
  return next;
}

export function parseHorizon(input: Record<string, unknown>): Comparison {
  const d = input.study;
  check(
    record(d) &&
      keys(d, [
        "atlas",
        "scenario",
        "candidate",
        "order",
        "diagnostics",
        "proofs",
        "targets",
        "definitions",
        "coverage",
        "questions",
      ]) &&
      record(d.atlas) &&
      d.atlas.candidate === "combined" &&
      record(d.atlas.provenance) &&
      member(["source", "combined", "ranking"], d.candidate) &&
      member(["whole_head", "unchanged"], input.pool) &&
      member([...reviewLimits, "all"], input.budget) &&
      Array.isArray(d.order) &&
      record(d.proofs) &&
      record(d.diagnostics) &&
      (d.coverage === null || text(d.coverage)) &&
      Array.isArray(d.questions) &&
      d.questions.length <= 5,
    "Horizon metadata",
  );
  const original = parseAtlas({
    ...input,
    study: d.atlas,
    budget: "all",
    pool: "whole_head",
  });
  let branch = original;
  if (d.scenario !== null) {
    check(
      d.candidate !== "source" &&
        record(d.scenario) &&
        d.scenario.candidate === "conditional" &&
        d.scenario.case === original.case &&
        d.scenario.repository === original.repository &&
        d.scenario.population === original.experiment?.population &&
        sameData(d.scenario.provenance, d.atlas.provenance),
      "Atlas scenario",
    );
    branch = parseAtlas({
      ...input,
      study: d.scenario,
      budget: "all",
      pool: "whole_head",
    });
    check(
      branch.rows.length === original.rows.length,
      "different scenario population",
    );
  }
  const sites = parseSites(d, locations(d.atlas.provenance));
  const ids = new Set(original.rows.map((r) => r.test));
  const ranks = new Map(d.order.map((s, i) => [s, i + 1]));
  const { diagnostics, proofs, candidate } = d;
  check(
    d.order.length === ranks.size &&
      d.order.every((s) => ids.has(s)) &&
      Object.keys(proofs).every((s) => ids.has(s)) &&
      Object.entries(diagnostics).every(
        ([sid, value]) => ids.has(sid) && text(value),
      ),
    "Horizon order or test",
  );
  const rows: ComparisonRow[] = original.rows.map((r, i) => {
    const from = branch.rows[i];
    check(
      r.test === from.test &&
        r.direct === from.direct &&
        r.label === from.label &&
        r.rationale === from.rationale &&
        sameData(r.reference, from.reference),
      "different scenario test",
    );
    if (r !== from && !from.candidate.atlas?.assumptions.length) {
      check(
        sameData({ ...r.candidate, rank: 0 }, { ...from.candidate, rank: 0 }),
        "unconditional scenario drift",
      );
    }
    const next = attach(
      from,
      ranks.get(r.test) ?? null,
      proofs[r.test],
      sites,
      candidate === "source",
    );
    if (!next.atlas && Object.hasOwn(diagnostics, r.test))
      next.missing_proof = diagnostics[r.test] as string;
    return { ...r, reference: { ...r.candidate }, candidate: next };
  });
  const eligible = new Set(rows.filter((r) => !r.direct).map((r) => r.test));
  check(
    !d.questions.length ||
      (candidate !== "source" &&
        d.coverage &&
        d.order.every((s) => !eligible.has(s))),
    "assistance eligibility",
  );
  const questions = d.questions.map((q) => {
    const step = parseStep(q, false, false);
    check(
      step.phase === "prerequisite" &&
        eligible.delete(step.symbol) &&
        diagnostics[step.symbol] === step.detail,
      "unattached review question",
    );
    sites.inside(step.symbol, "head", step.site[0], step.site[2]);
    return step;
  });
  sites.complete();
  const subset = project(rows, input.pool, input.budget);
  return {
    ...original,
    rows: subset,
    reference: "atlas",
    candidate,
    budget: input.budget,
    pool: input.pool,
    reference_scores: totals(subset, "reference", input.budget),
    candidate_scores: totals(subset, "candidate", input.budget),
    experiment: {
      ...original.experiment!,
      horizon: true,
      coverage: d.coverage,
      questions,
      origins: { reference: "atlas-v1", candidate: "horizon-v1" },
    },
  };
}

export async function verifyHorizon(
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
    "Horizon study identity",
  );
}
