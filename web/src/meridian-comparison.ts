// Whole-head orders travel together. Filter only after rebuilding both
// layers, so a direct edit cannot occupy an unchanged slot.
import {
  detail,
  parseSites,
  project,
  type AtlasProof,
  type Scenario,
} from "./atlas-comparison";
import {
  member,
  record,
  requireValid as check,
  sameData,
  text,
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
import pins from "./meridian-index.json" with { type: "json" };

const prism: Record<string, Scenario[][]> = {
  prefix: [[]],
  session: [["http-session-v1"], ["async-loop-v1", "http-session-v1"]],
  table: [["pandas-columns-v1"], ["numpy-range-v1", "pandas-columns-v1"]],
  script: [["python-script-v1"]],
  console: [["posix-pipe-v1", "project-script-v1", "pytest-param-v1"]],
  "closed-call": [[]],
};
const scenarios = [
  "native-package-v1",
  "pytest-provider-v1",
  "socket-setup-v1",
] as const;
const fields = [
  "candidate",
  "prior",
  "proofs",
  "order",
  "definitions",
  "targets",
];

function applyLayer(
  prior: Comparison,
  data: Record<string, unknown>,
  locate: ReturnType<typeof locations>,
  successor: boolean,
  diagnostics: unknown,
) {
  check(
    keys(data, successor ? [...fields, "stops", "prior_stops"] : fields) &&
      prior.candidate === data.candidate &&
      record(data.proofs) &&
      Array.isArray(data.order),
    "study layer",
  );
  const tests = new Map(prior.rows.map((r) => [r.test, r]));
  const sites = parseSites(data, locate);
  const proofs = new Map<string, AtlasProof>();
  const additions: string[] = [];
  for (const [id, raw] of Object.entries(data.proofs)) {
    const row = tests.get(id);
    check(
      row &&
        !row.direct &&
        record(raw) &&
        typeof raw.kind === "string" &&
        Array.isArray(raw.assumptions) &&
        (!raw.assumptions.length || data.candidate === "combined"),
      "decision",
    );
    const cut = raw.kind === (successor ? "guard-dominance" : "closed-call");
    const valid = successor
      ? (cut || raw.kind === "scoped-call") &&
        (!cut || !raw.assumptions.length) &&
        sameData(
          raw.assumptions,
          scenarios.filter((k) => (raw.assumptions as unknown[]).includes(k)),
        )
      : Object.hasOwn(prism, raw.kind) &&
        prism[raw.kind].some((mode) => sameData(mode, raw.assumptions));
    check(valid, "assumptions");
    if (cut)
      check(
        raw.action === "exclude" &&
          row.candidate.rank &&
          row.candidate.witness?.path_revision === "both",
        "missing bilateral selection",
      );
    else {
      check(raw.action === "add" && row.candidate.rank === null, "recovery");
      additions.push(id);
    }
    // The shared source checker accepts only Atlas scenarios. Each
    // successor's own vocabulary is validated above, independently.
    const proof = sites.proof(id, { ...raw, assumptions: [] }, false)!;
    proof.assumptions = raw.assumptions as Scenario[];
    for (const steps of [proof.base!, proof.head!]) {
      const phases = steps.map((s) => s.phase);
      check(
        (!cut || phases.at(-2) === "bypass") &&
          !phases.slice(0, -2).includes("bypass"),
        "bypass position",
      );
      if (!cut || successor) check(phases.includes("invocation"), "invocation");
      if (successor && cut)
        check(phases.includes("argument") && phases.includes("guard"), "guard");
      if (!successor && cut)
        check(
          steps.at(-2)!.symbol === id &&
            sameData(steps.at(-2)!.site, steps[0].site),
          "reference bypass",
        );
    }
    proofs.set(id, proof);
  }
  sites.complete();
  const stops = new Map<string, string>();
  {
    check(record(diagnostics), "search stops");
    for (const [id, reason] of Object.entries(diagnostics)) {
      check(
        tests.has(id) && (!successor || !proofs.has(id)) && text(reason),
        "unsupported step",
      );
      stops.set(id, successor ? reason : "Prism · " + reason);
    }
  }
  const order = prior.candidate_scores.picks
    .filter((id) => !proofs.has(id))
    .concat(additions.sort(compareIdentifiers));
  check(sameData(order, data.order), "selection order");
  const ranks = new Map(order.map((id, i) => [id, i + 1]));
  const rows = prior.rows.map((row) => {
    const candidate = detail(
      row.candidate,
      ranks.get(row.test) ?? null,
      proofs.get(row.test) ?? null,
      sites,
    );
    if (!candidate.atlas && stops.has(row.test))
      candidate.missing_proof = stops.get(row.test)!;
    return { ...row, reference: row.candidate, candidate };
  });
  return { ...prior, rows, candidate_scores: totals(rows, "candidate", "all") };
}

export function parseMeridian(input: Record<string, unknown>): Comparison {
  const d = input.study;
  check(
    record(d) &&
      member(["whole_head", "unchanged"], input.pool) &&
      member([...reviewLimits, "all"], input.budget) &&
      member(["source", "combined"], d.candidate) &&
      record(d.prior) &&
      record(d.prior.prior) &&
      record(d.prior.prior.atlas) &&
      record(d.prior.prior.atlas.provenance),
    "Meridian metadata",
  );
  const h = parseHorizon({
    ...input,
    study: d.prior.prior,
    pool: "whole_head",
    budget: "all",
  });
  const locate = locations(d.prior.prior.atlas.provenance);
  const p = applyLayer(h, d.prior, locate, false, d.prior_stops);
  const m = applyLayer(p, d, locate, true, d.stops);
  const rows = project(m.rows, input.pool, input.budget);
  const empty = !rows.some((r) => !r.direct && r.candidate.rank);
  return {
    ...h,
    rows,
    reference: "prism",
    candidate: d.candidate,
    pool: input.pool,
    budget: input.budget,
    reference_scores: totals(rows, "reference", input.budget),
    candidate_scores: totals(rows, "candidate", input.budget),
    experiment: {
      ...h.experiment!,
      horizon: false,
      meridian: true,
      coverage: empty
        ? "Inspect the first unresolved prerequisite for each test. An empty queue cannot establish that the change is safe."
        : null,
      questions: empty ? h.experiment?.questions : [],
      origins: { reference: "prism-v1", candidate: "meridian-v1" },
    },
  };
}
export async function verifyMeridian(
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
    "Meridian study identity",
  );
}
