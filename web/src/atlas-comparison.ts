// Graph witnesses are encoded once, independently of the experimental
// operation proofs. A trace never acquires a synthetic call edge or score.
import {
  labels,
  maxRows,
  member,
  positive,
  record,
  requireValid as check,
  sameData,
  sides,
  statusAt,
  symbol,
  text,
  totals,
  type Comparison,
  type ComparisonDetail,
  type ComparisonRow,
  type Decision,
} from "./comparison-rules";
import {
  digest,
  keys,
  locations,
  readDetail,
  readEdges,
  readTargets,
} from "./semantic-comparison";
import { projectionHash, verifyLifecycle } from "./lifecycle-comparison";
import { reviewLimits } from "./test-review";
import type { DependencyEdge } from "./types";
import pins from "./atlas-index.json" with { type: "json" };

export const phases = {
  test: "Test definition",
  import: "Import",
  setup: "Setup",
  fixture: "Fixture request",
  activation: "Activation",
  factory: "Factory",
  binding: "Binding",
  registration: "Registration",
  invocation: "Invocation",
  guard: "Guard",
  yield: "Yield",
  iteration: "Iteration",
  argument: "Argument",
  operation: "Changed expression",
  bypass: "Bypass",
  teardown: "Teardown",
  return: "Return",
  constructor: "Constructor",
  receiver: "Receiver",
  plugin: "Plugin",
  request: "Request",
  prerequisite: "Prerequisite",
  definition: "Definition",
  allocation: "Allocation",
  exception: "Exception",
  storage: "Field assignment",
};
export const historical = {
  "pytest-json-v1":
    "Nested pytest 7.4.4, pluggy 1.3.0, xdist 3.5.0 and pytest-metadata 3.1.1 under the recorded reporting options.",
  "aiohttp-signal-v1":
    "Python 3.10 with aiohttp 3.9.5, aiosignal 1.3.1, pure Python frozenlist 1.4.1, pytest 7.4.4 and pytest-aiohttp 1.0.5 in auto mode. Requires the event loop and fixture service.",
};
export type InheritedScenario = keyof typeof historical;
export const scenarios = {
  "socket-setup-v1":
    "Assume a local IPv4 stream socket can be created and configured, and any preceding clock or sleep calls complete. No connection or network response is established.",
  "native-package-v1":
    "Assume the native package for this revision is installed and its recorded exports are available. The native implementation is outside Python source analysis.",
  "pytest-provider-v1":
    "Assume ordinary pytest delivery of the recorded local fixture with no competing plugins, overrides or setup failures.",

  "http-session-v1":
    "Assume the HTTP session opens normally and its get method is available. No network response is assumed.",
  "async-loop-v1":
    "Assume the new event loop starts and schedules the explicit coroutine. Follow each await to the changed statement.",
  "pandas-columns-v1":
    "Assume pandas constructs and sorts the recorded rows, selects the named columns and reports memory usage for the index and columns.",
  "numpy-range-v1":
    "Assume NumPy produces the requested sequence of integers before the test builds the rows.",
  "python-script-v1":
    "Assume normal unittest setup, an absolute script path, a working temporary directory, successful interpreter launch, imports and parser setup. The build outcome is unknown.",
  "pytest-param-v1":
    "Assume pytest supplies the first declared fixture parameter without interference from other plugins.",
  "project-script-v1":
    "Assume the installed command matches this revision’s project.scripts entry, with the recorded working directory, imports and argument parser available.",
  "posix-pipe-v1":
    "Assume the system creates a POSIX pipe and allows the write descriptor to be inherited.",
  "pytest-installed-v1":
    "CPython 3.11.9, pytest 7.4.4 and pluggy 1.3.0. The only pytest11 entry in the captured metadata must be installed from that revision and active in both isolated sessions. No competing plugins or configuration.",
  "pytest-nested-v1":
    "CPython 3.11.9, pytest 7.4.4 and pluggy 1.3.0. Select one synchronous test. Load the named module once, with autoload disabled. Assume isolated in-process pytester sessions and successful temporary file operations.",
  "pydantic-v2-construction-v1":
    "Conditional on ordinary Pydantic 2 model construction and availability of the recorded dependencies in both revisions.",
  "flask-registration-v1":
    "Flask 2.2.5 and pytest 7.4.4, no autoload or coverage options. Earlier siblings are already loaded. A local template requires PyYAML 6.0.2. Registration does not establish a request.",
  "drf-fields-v1":
    "Django 3.2.25 and Django REST framework 3.14.0. Isolated unittest, clean default settings and test environment setup before serializer validation.",
  "session-first-v1":
    "Requests 2.32.3, a fresh Session and first demand in an isolated unittest. Warnings and logging are nonfatal. No network response is established.",
  "pytest-explicit-v1":
    "CPython 3.11.9, pytest 7.4.4 and pytest-asyncio 0.23.8 in strict mode. Isolated test, explicit plugin, clean options and fresh temporary storage.",
  "testcase-setup-v1":
    "CPython 3.12.0, pytest 7.4.4 and mock 5.1.0. Ordinary TestCase delivery under direct root discovery, with no competing plugins or overrides.",
};
export type Scenario = keyof typeof scenarios;
const drivers: Record<string, Scenario> = {
  plugin: "pytest-explicit-v1",
  factory: "pytest-explicit-v1",
  fixture: "pytest-explicit-v1",
  registration: "flask-registration-v1",
  framework: "drf-fields-v1",
  generator: "session-first-v1",
};
export type Step = {
  phase: keyof typeof phases;
  symbol: string;
  site: [number, number | null, number, number | null];
  snippet: string | null;
  detail: string;
};
export type AtlasProof = {
  action: "add" | "exclude" | "upgrade" | "retain";
  reason: string;
  kind: string;
  assumptions: Scenario[];
  base?: Step[];
  head?: Step[];
};
const revisions = ["base", "head"] as const;
type Rev = (typeof revisions)[number];
const fields = (x: unknown, expected: string[]): x is Record<string, unknown> =>
  record(x) && keys(x, expected);
const col = (x: unknown): x is number =>
  typeof x === "number" && Number.isSafeInteger(x) && x >= 0 && x <= 200000;
const encoder = new TextEncoder();

export function parseStep(
  raw: unknown,
  previous: boolean,
  exact: boolean,
): Step {
  check(
    fields(raw, ["phase", "symbol", "site", "snippet", "detail"]) &&
      symbol(raw.symbol) &&
      member(Object.keys(phases), raw.phase) &&
      Array.isArray(raw.site) &&
      raw.site.length === 4 &&
      text(raw.detail) &&
      (raw.snippet === null ||
        (text(raw.snippet) && [...raw.snippet].length <= 240)),
    "timeline step",
  );
  const [line, c, end, z] = raw.site;
  check(
    positive(line) &&
      positive(end) &&
      line <= end &&
      ((previous && !exact && c === null && z === null) ||
        (col(c) && col(z) && (line < end || c < z))),
    "timeline coordinates",
  );
  if (raw.snippet !== null && c !== null) {
    const bytes = encoder.encode(raw.snippet);
    for (const p of line === end ? [c, z] : [c]) {
      check(
        p <= bytes.length && (p === bytes.length || (bytes[p] & 0xc0) !== 0x80),
        "source byte column",
      );
    }
  }
  return {
    phase: raw.phase as Step["phase"],
    symbol: raw.symbol,
    site: [line, c, end, z],
    snippet: raw.snippet,
    detail: raw.detail,
  };
}

export function parseSites(
  study: Record<string, unknown>,
  locate: ReturnType<typeof locations>,
) {
  const bounds = readTargets(study.definitions, locate),
    targets = readTargets(study.targets, locate);
  const checked = new Set<string>(),
    used = new Set<string>();
  function inside(id: string, rev: Rev, a?: number, b?: number, exact = false) {
    const def = bounds.get(id)?.[rev];
    check(
      def &&
        (a === undefined ||
          (b !== undefined &&
            a <= b &&
            a >= def[1] &&
            b <= def[2] &&
            (!exact || (a === def[1] && b === def[2])))),
      "definition bounds",
    );
    checked.add(rev + id);
  }
  for (const [id, group] of targets)
    for (const rev of revisions) {
      const range = group[rev];
      if (range) inside(id, rev, range[1], range[2], true);
    }
  function proof(
    test: string,
    raw: unknown,
    previous: boolean,
  ): AtlasProof | null {
    if (raw === null) return null;
    check(
      record(raw) &&
        member(["add", "upgrade", "exclude", "retain"], raw.action) &&
        text(raw.kind) &&
        text(raw.reason) &&
        Array.isArray(raw.assumptions) &&
        raw.assumptions.length <= 1 &&
        (!raw.assumptions.length ||
          raw.action === "add" ||
          raw.action === "upgrade") &&
        (!raw.assumptions.length ||
          (previous
            ? raw.kind === "setup" && raw.assumptions[0] === "testcase-setup-v1"
            : Object.hasOwn(drivers, raw.kind) &&
              raw.assumptions[0] === drivers[raw.kind])),
      "scenario",
    );
    const trace = raw.action !== "retain";
    check(
      keys(raw, [
        "action",
        "kind",
        "reason",
        "assumptions",
        ...(trace ? revisions : []),
      ]),
      "bilateral evidence",
    );
    const result: AtlasProof = {
      kind: raw.kind,
      reason: raw.reason,
      action: raw.action,
      assumptions: raw.assumptions as Scenario[],
    };
    if (!trace) return result;
    for (const rev of revisions) {
      const list = raw[rev];
      check(
        Array.isArray(list) && list.length >= 2 && list.length <= 32,
        "timeline length",
      );
      const steps: Step[] = (result[rev] = list.map((item, i) => {
        const last = i === list.length - 1;
        const step = parseStep(item, previous, last);
        check(
          (i === 0) === (step.phase === "test") &&
            last === (step.phase === "operation"),
          "timeline order",
        );
        inside(step.symbol, rev, step.site[0], step.site[2]);
        return step;
      }));
      check(
        (raw.action === "exclude") === steps.some((s) => s.phase === "bypass"),
        "inconsistent bypass",
      );
      const endpoint = steps.at(-1)!.symbol;
      check(
        steps[0].symbol === test &&
          endpoint !== test &&
          targets.get(endpoint)?.[rev],
        "operation endpoint",
      );
      used.add(endpoint);
    }
    check(
      result.base!.at(-1)!.symbol === result.head!.at(-1)!.symbol,
      "bilateral target",
    );
    return result;
  }
  function complete() {
    let size = 0;
    for (const value of bounds.values()) size += Object.keys(value).length;
    check(
      checked.size === size && used.size === targets.size,
      "unused source metadata",
    );
  }
  return { proof, inside, complete, targets, used };
}

export function detail(
  reference: ComparisonDetail,
  rank: number | null,
  proof: AtlasProof | null,
  sites: ReturnType<typeof parseSites>,
): ComparisonDetail {
  if (!proof) return { ...reference, rank };
  const decision: Decision = {
    kind: proof.kind,
    reason: proof.reason,
    action: proof.action === "exclude" ? "remove" : proof.action,
  };
  if (proof.action === "retain")
    return { ...reference, rank, decision, missing_proof: proof.reason };
  const withheld = proof.action === "exclude";
  const terminal = proof.head!.at(-1)!;
  return {
    rank,
    witness: null,
    withheld: withheld ? reference.witness : null,
    edges: withheld ? reference.edges : [],
    // Withheld graph paths still end at their original changed definition.
    // The timeline independently names the bypassed expression.
    target: withheld ? reference.target : sites.targets.get(terminal.symbol),
    decision,
    operations: { base: {}, head: {} },
    exit_reason: null,
    missing_proof: null,
    atlas: proof,
  };
}

export function project(
  rows: ComparisonRow[],
  pool: Comparison["pool"],
  budget: Comparison["budget"],
) {
  const included = rows.filter((r) => pool === "whole_head" || !r.direct);
  // Remove direct edits before recomputing either order or the visible cutoff.
  for (const side of sides) {
    included
      .filter((r) => r[side].rank !== null)
      .sort((a, b) => a[side].rank! - b[side].rank!)
      .forEach((r, i) => (r[side].rank = i + 1));
  }
  for (const row of included) row.status = statusAt(row, budget);
  return included;
}

export function parseAtlas(input: Record<string, unknown>): Comparison {
  const data = input.study;
  check(
    keys(input, ["budget", "pool", "study", "version", "checksum"]) &&
      digest(input.checksum) &&
      member(["whole_head", "unchanged"], input.pool) &&
      member([...reviewLimits, "all"], input.budget) &&
      fields(data, [
        "case",
        "repository",
        "population",
        "review",
        "reference",
        "candidate",
        "provenance",
        "targets",
        "definitions",
        "graph",
        "rows",
        "counts",
      ]) &&
      data.review === "draft" &&
      text(data.case) &&
      text(data.repository) &&
      text(data.population) &&
      data.reference === "safe_runner" &&
      member(["combined", "conditional", "ranking"], data.candidate),
    "Atlas metadata",
  );
  const source = data.provenance;
  check(
    fields(source, ["base", "head", "inputs_sha256", "files"]) &&
      digest(source.base) &&
      digest(source.head) &&
      digest(source.inputs_sha256),
    "revision identity",
  );
  const locate = locations(source),
    sites = parseSites(data, locate);
  check(
    record(data.graph) && data.graph.source === "safe-runner-v1",
    "graph origin",
  );
  const graph = readEdges(
    data.graph,
    data.reference,
    "safe-runner-v1",
    data.population,
    locate,
  );
  for (const edge of graph.edges.values()) {
    for (const rev of revisions)
      for (const { location: a, target_location: b } of edge[
        rev === "base" ? "before" : "after"
      ]) {
        sites.inside(edge.source, rev, a.line, a.end_line);
        sites.inside(edge.target, rev, b.line, b.end_line, true);
      }
  }
  check(
    Array.isArray(data.rows) && data.rows.length <= maxRows,
    "test inventory",
  );
  const ids = new Set<string>(),
    current = new Set<number>(),
    identities = new Map<string, DependencyEdge>();
  const rows: ComparisonRow[] = [];
  for (const raw of data.rows) {
    check(
      fields(raw, [
        "test",
        "label",
        "direct",
        "rationale",
        "reference",
        "rank",
        "previous",
        "proof",
        "inherited",
      ]) &&
        symbol(raw.test) &&
        !ids.has(raw.test) &&
        member(labels, raw.label) &&
        typeof raw.direct === "boolean" &&
        (raw.rationale === null || text(raw.rationale)) &&
        record(raw.reference) &&
        raw.reference.decision === null &&
        raw.reference.withheld === null,
      "Atlas row",
    );
    const { test, rank, direct } = raw;
    ids.add(test);
    sites.inside(test, "head");
    const reference = readDetail(
      raw.reference,
      test,
      direct,
      graph,
      sites.targets,
      sites.used,
      locate,
      identities,
    );
    const prior = sites.proof(test, raw.previous, true),
      proof = sites.proof(test, raw.proof, false);
    const existing = reference.witness;
    if (raw.inherited !== null) {
      check(
        typeof raw.inherited === "string" &&
          Object.hasOwn(historical, raw.inherited) &&
          existing?.path_revision === "both" &&
          existing.reason === "Resolved call path" &&
          (!proof || proof.action === "retain"),
        "historical framework path",
      );
      reference.scenario = raw.inherited as InheritedScenario;
    }
    if (prior) {
      if (prior.action !== "retain") {
        check(
          prior.action !== "exclude" &&
            existing?.path_revision === "both" &&
            existing.evidence_path.at(-1) === prior.head!.at(-1)!.symbol,
          "detached prior proof",
        );
        reference.atlas = prior;
      } else reference.missing_proof = prior.reason;
      reference.decision = {
        kind: prior.kind,
        action: prior.action,
        reason: prior.reason,
      };
    }
    if (rank !== null) {
      check(
        positive(rank) && rank <= maxRows && !current.has(rank),
        "Atlas rank",
      );
      current.add(rank);
    }
    const action = proof?.action ?? "retain";
    check(
      !proof?.assumptions.length || data.candidate === "conditional",
      "scenario selection",
    );
    check(
      action === "retain"
        ? (rank !== null) === !!existing
        : action === "add"
          ? !direct && !existing && rank !== null
          : !direct &&
            existing?.reason === "Conservative module/import dependency" &&
            existing.path_revision === "both" &&
            (rank === null) === (action === "exclude"),
      "decision versus order",
    );
    const candidate = detail(reference, rank, proof, sites);
    rows.push({
      test,
      label: raw.label,
      status: "outside",
      direct,
      rationale: raw.rationale,
      reference,
      candidate,
    });
  }
  sites.complete();
  check(
    graph.edges.size === graph.used.size &&
      [current, graph.ranks].every((set) =>
        [...set].every((r) => r <= set.size),
      ) &&
      sameData(data.counts, [rows.length, graph.ranks.size, current.size]),
    "comparison counts",
  );
  const subset = project(rows, input.pool, input.budget);
  return {
    case: data.case,
    repository: data.repository,
    reference: data.reference,
    candidate: data.candidate,
    pool: input.pool,
    budget: input.budget,
    rows: subset,
    reference_scores: totals(subset, "reference", input.budget),
    candidate_scores: totals(subset, "candidate", input.budget),
    experiment: {
      atlas: true,
      population: data.population,
      base: source.base,
      head: source.head,
      inputs_sha256: source.inputs_sha256,
      origins: { reference: "safe-runner-v1", candidate: "atlas-v1" },
    },
  };
}

export async function verifyAtlas(
  raw: Record<string, unknown>,
  result: Comparison,
) {
  await verifyLifecycle(raw);
  // This pin is supplied by the dashboard release independently of the file.
  // It establishes projection identity, not human review or source authenticity.
  const index: Record<string, Record<string, string>> = pins;
  check(
    record(raw.study) &&
      Object.hasOwn(index, result.case) &&
      index[result.case][result.candidate] ===
        (await projectionHash(raw.study)),
    "study identity",
  );
}
