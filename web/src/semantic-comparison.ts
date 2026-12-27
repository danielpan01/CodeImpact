// Decode the compact local export independently of the Python receipt reader.
// Source tables only provide bounds. They do not authenticate an imported file.
import { attachLifecycle, lifecycleReleases } from "./lifecycle-comparison";
import type { DependencyEdge } from "./types";
import { reviewLimits } from "./test-review";
import {
  checkDetail,
  checkPath,
  maxRows,
  labels,
  member,
  positive,
  pythonFile,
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
  type Side,
} from "./comparison-rules";

const releases = {
  shipped: "http-dispatch-v1",
  async: "http-dispatch-v1",
  policy: "http-dispatch-v1",
  transfer: "http-dispatch-v1",
  http: "http-dispatch-v1",
  scope: "module-scope-v1",
  package: "package-dispatch-v1",
  batch: "batch-pipeline-v1",
  exported: "exported-helper-v1",
  arguments: "argument-dispatch-v1",
  receivers: "semantic-flow-v1",
  safety: "semantic-flow-v1",
  receiver: "semantic-flow-v1",
  parser: "semantic-flow-v1",
  exception: "semantic-flow-v1",
  prerequisite: "semantic-flow-v1",
  isolation: "semantic-flow-v1",
  factory: "semantic-flow-v1",
  bypass: "semantic-flow-v1",
  dependencies: "semantic-flow-v1",
  ranking: "semantic-flow-v1",
  combined: "semantic-flow-v1",
} as const;
type Revision = "base" | "head";
const revisions = ["base", "head"] as const;
const budgets = [...reviewLimits, "all"] as const;
export const digest = (v: unknown): v is string =>
  typeof v === "string" && /^[a-f0-9]{64}$/.test(v);
export const keys = (data: Record<string, unknown>, names: string[]) =>
  Object.keys(data).length === names.length &&
  names.every((n) => Object.hasOwn(data, n));
const subset = (v: unknown): v is Record<string, unknown> =>
  record(v) &&
  Object.keys(v).length > 0 &&
  Object.keys(v).every((k) => member(revisions, k));

export function locations(provenance: Record<string, unknown>) {
  const paths = provenance.files;
  check(record(paths) && Object.keys(paths).length <= 600, "source inventory");
  const counts = { base: 0, head: 0 };
  for (const [path, lines] of Object.entries(paths)) {
    check(pythonFile(path) && subset(lines), "source path");
    for (const rev of revisions)
      if (Object.hasOwn(lines, rev)) {
        const n = lines[rev];
        check(
          positive(n) && n <= 200_001 && ++counts[rev] <= 300,
          "source length",
        );
      }
  }
  return (path: string, rev: Revision, line: unknown, end: unknown) => {
    const file = paths[path];
    const bound = record(file) && file[rev];
    check(
      positive(bound) &&
        positive(line) &&
        positive(end) &&
        line <= end &&
        end <= bound,
      rev + " source range",
    );
    return { path, line, end_line: end };
  };
}
type Locate = ReturnType<typeof locations>;

export function readTargets(targets: unknown, locate: Locate) {
  check(
    record(targets) && Object.keys(targets).length <= 2 * maxRows,
    "changed definitions",
  );
  const result = new Map<string, NonNullable<ComparisonDetail["target"]>>();
  for (const [id, ranges] of Object.entries(targets)) {
    check(symbol(id) && subset(ranges), "changed symbol");
    const target: NonNullable<ComparisonDetail["target"]> = {};
    for (const rev of revisions) {
      if (!Object.hasOwn(ranges, rev)) continue;
      const coords = ranges[rev];
      check(Array.isArray(coords) && coords.length === 2, "changed range");
      const { path, line, end_line } = locate(
        id.split("::")[0],
        rev,
        coords[0],
        coords[1],
      );
      target[rev] = [path, line, end_line];
    }
    result.set(id, target);
  }
  return result;
}

export function readEdges(
  value: unknown,
  engine: string,
  release: string,
  population: string,
  locate: Locate,
) {
  check(
    record(value) && keys(value, ["source", "edges"]) && record(value.edges),
    "evidence archive",
  );
  const { source: archive, edges } = value;
  check(
    (typeof archive === "string" && archive === release) ||
      (archive === "semantic-flow-v1" &&
        engine === "shipped" &&
        (population === "general" || population === "enriched")) ||
      (archive === "module-scope-v1" &&
        (engine === "http" || engine === "shipped")) ||
      (archive === null &&
        release !== "semantic-flow-v1" &&
        release !== "lifecycle-flow-v1" &&
        !Object.keys(edges).length),
    "historical evidence source",
  );
  const parsed = new Map<string, DependencyEdge>();
  for (const [id, entry] of Object.entries(edges)) {
    check(
      digest(id) && Array.isArray(entry) && entry.length === 5,
      "edge identity",
    );
    const [source, kind, target, base, head] = entry;
    check(
      symbol(source) &&
        symbol(target) &&
        source !== target &&
        member(["call", "module", "import", "fixture"], kind),
      "typed edge",
    );
    const expand = (group: unknown, rev: Revision) => {
      check(Array.isArray(group) && group.length <= 256, "edge location count");
      return group.map((row) => {
        check(Array.isArray(row) && row.length === 4, "edge ranges");
        return {
          text: "Caller → dependency",
          location: locate(source.split("::")[0], rev, row[0], row[1]),
          target_location: locate(target.split("::")[0], rev, row[2], row[3]),
        };
      });
    };
    const before = expand(base, "base"),
      after = expand(head, "head");
    check(before.length || after.length, "empty edge");
    parsed.set(id, {
      id,
      source,
      kind,
      target,
      before,
      after,
      revision: before.length ? (after.length ? "both" : "before") : "after",
    });
  }
  return {
    archive,
    edges: parsed,
    used: new Set<string>(),
    ranks: new Set<number>(),
  };
}

function readDecision(raw: unknown, rank: unknown, withheld: unknown) {
  if (raw === null)
    return { decision: null, operations: { base: {}, head: {} } };
  check(
    record(raw) &&
      keys(raw, ["action", "kind", "reason", "operations"]) &&
      record(raw.operations) &&
      keys(raw.operations, ["base", "head"]) &&
      text(raw.reason) &&
      text(raw.kind) &&
      member(["add", "upgrade", "remove", "retain", "diagnostic"], raw.action),
    "decision",
  );
  if (raw.action === "add" || raw.action === "upgrade")
    check(positive(rank), "unranked decision");
  if (raw.action === "remove")
    check(withheld && rank === null, "withheld decision");
  const decision: Decision = {
    action: raw.action,
    kind: raw.kind,
    reason: raw.reason,
  };
  return { decision, operations: raw.operations };
}

export function readDetail(
  raw: unknown,
  id: string,
  direct: boolean,
  arm: ReturnType<typeof readEdges>,
  targets: ReturnType<typeof readTargets>,
  used: Set<string>,
  locate: Locate,
  identities: Map<string, DependencyEdge>,
): ComparisonDetail {
  check(
    record(raw) && keys(raw, ["rank", "witness", "withheld", "decision"]),
    "test result",
  );
  const { rank, witness, withheld } = raw;
  if (rank !== null) {
    check(
      positive(rank) && rank <= maxRows && !arm.ranks.has(rank),
      "duplicate or invalid rank",
    );
    arm.ranks.add(rank);
  }
  const unavailable = arm.archive === null;
  const prior = withheld !== null;
  if (unavailable)
    check(
      witness === null && !prior && raw.decision === null,
      "unavailable archive",
    );
  if (prior)
    check(
      rank === null && witness === null && record(withheld) && !direct,
      "withheld path",
    );
  const active = prior ? withheld : witness;
  const { decision, operations } = readDecision(raw.decision, rank, withheld);
  const edges: DependencyEdge[] = [];
  if (active !== null) {
    check(
      record(active) &&
        keys(active, [
          "symbol",
          "reason",
          "kind",
          "distance",
          "score",
          "path_revision",
          "evidence_path",
          "evidence_edges",
        ]) &&
        Array.isArray(active.evidence_edges) &&
        active.evidence_edges.length < 128,
      "witness fields",
    );
    for (const key of active.evidence_edges) {
      const edge = arm.edges.get(key);
      check(edge, "missing edge");
      arm.used.add(key);
      edges.push(edge);
    }
  }
  const detail = {
    rank,
    witness: active,
    operations,
    edges,
    missing_proof: null,
    exit_reason: null,
  };
  checkDetail(
    id,
    detail,
    unavailable ? "unavailable" : prior ? "withheld" : "ordinary",
  );
  checkPath(detail, identities);
  for (const rev of revisions) {
    for (const item of Object.values(detail.operations[rev]))
      locate(item[0], rev, item[1], item[2]);
  }
  const result: ComparisonDetail = { ...detail, decision, unavailable };
  if (detail.witness) {
    const path = detail.witness.evidence_path;
    const target = targets.get(path[path.length - 1]);
    check(target, "missing changed target");
    used.add(path[path.length - 1]);
    if (path.length === 1) {
      check(
        direct &&
          target.head &&
          !!target.base === (detail.witness.path_revision === "both"),
        "direct edit",
      );
    } else {
      const last = edges.at(-1)!;
      for (const rev of revisions) {
        const sites = rev === "base" ? last.before : last.after;
        const range = target[rev];
        for (const { target_location: site } of sites)
          check(
            range &&
              site.path === range[0] &&
              site.line === range[1] &&
              site.end_line === range[2],
            "target range",
          );
      }
    }
    result.target = target;
    if (prior) {
      result.withheld = detail.witness;
      result.witness = null;
    }
  }
  return result;
}

export function parseSemantic(input: Record<string, unknown>): Comparison {
  const lifecycle = input.version === "lifecycle-comparison-v1";
  const origins: Record<string, string> = lifecycle
    ? lifecycleReleases
    : releases;

  check(
    keys(input, [
      "version",
      "review",
      "case",
      "repository",
      "population",
      "pool",
      "budget",
      "reference",
      "candidate",
      "provenance",
      "targets",
      "evidence",
      "rows",
      "budget_scores",
      ...(lifecycle ? ["lifecycle", "checksum"] : []),
    ]),
    "file fields",
  );
  check(input.review === "draft", "draft review");
  check(
    text(input.case) &&
      text(input.repository) &&
      text(input.population) &&
      member(["whole_head", "unchanged"], input.pool) &&
      member(budgets, input.budget) &&
      member(Object.keys(origins), input.reference) &&
      member(Object.keys(origins), input.candidate),
    "case, engine or budget",
  );
  const provenance = input.provenance;
  check(
    record(provenance) &&
      keys(provenance, ["base", "head", "inputs_sha256", "files"]) &&
      digest(provenance.base) &&
      digest(provenance.head) &&
      digest(provenance.inputs_sha256),
    "revision provenance",
  );
  const locate = locations(provenance);
  const targets = readTargets(input.targets, locate);
  const used = new Set<string>();
  check(
    record(input.evidence) && keys(input.evidence, [...sides]),
    "engine evidence",
  );
  const population = lifecycle
    ? input.population.replace(/^semantic-/, "")
    : input.population;
  const arms = {
    reference: readEdges(
      input.evidence.reference,
      input.reference,
      origins[input.reference],
      population,
      locate,
    ),
    candidate: readEdges(
      input.evidence.candidate,
      input.candidate,
      origins[input.candidate],
      population,
      locate,
    ),
  };
  const same = input.reference === input.candidate;
  if (same)
    check(
      sameData(input.evidence.reference, input.evidence.candidate),
      "same engine",
    );
  check(
    Array.isArray(input.rows) && input.rows.length <= maxRows,
    "test inventory",
  );
  const seen = new Set<string>(),
    identities = new Map<string, DependencyEdge>();
  const rows: ComparisonRow[] = [];
  for (const raw of input.rows as unknown[]) {
    check(
      record(raw) &&
        keys(raw, [
          "test",
          "label",
          "direct",
          "status",
          "reference",
          "candidate",
        ]) &&
        symbol(raw.test) &&
        !seen.has(raw.test) &&
        member(labels, raw.label) &&
        typeof raw.direct === "boolean",
      "test or draft label",
    );
    check(
      !raw.direct || input.pool === "whole_head",
      "direct test in unchanged pool",
    );
    const { test, direct } = raw;
    locate(test.split("::")[0], "head", 1, 1);
    seen.add(test);
    const side = (name: Side) =>
      readDetail(
        raw[name],
        test,
        direct,
        arms[name],
        targets,
        used,
        locate,
        identities,
      );
    const pair = { reference: side("reference"), candidate: side("candidate") };
    if (same) check(sameData(raw.reference, raw.candidate), "same engine");
    const a = pair.reference.witness,
      b = pair.candidate.witness;
    if (
      arms.reference.archive &&
      arms.candidate.archive &&
      (a?.distance === 0 || b?.distance === 0)
    )
      check(
        a?.distance === 0 &&
          b?.distance === 0 &&
          a.path_revision === b.path_revision,
        "direct edit mismatch",
      );
    const status = statusAt(pair, input.budget);
    check(status === raw.status, "selection status");
    rows.push({ test, label: raw.label, status, ...pair });
  }
  check(used.size === targets.size, "detached target");
  check(
    record(input.budget_scores) && keys(input.budget_scores, [...sides]),
    "budget totals",
  );
  for (const side of sides) {
    const { used, edges, ranks } = arms[side],
      matrix = input.budget_scores[side];
    check(used.size === edges.size, "detached evidence");
    check(
      [...ranks].every((r) => r <= ranks.size),
      "non-contiguous ranks",
    );
    check(record(matrix) && keys(matrix, [...budgets]), "budget coverage");
    for (const k of budgets)
      check(
        sameData(totals(rows, side, k).counts, matrix[k]),
        side + " totals at " + k,
      );
  }
  if (lifecycle) attachLifecycle(input, rows, locate);
  return {
    case: input.case,
    repository: input.repository,
    pool: input.pool,
    budget: input.budget,
    reference: input.reference,
    candidate: input.candidate,
    rows,
    reference_scores: totals(rows, "reference", input.budget),
    candidate_scores: totals(rows, "candidate", input.budget),
    experiment: {
      ...(lifecycle ? { lifecycle } : {}),
      population: input.population,
      base: provenance.base,
      head: provenance.head,
      inputs_sha256: provenance.inputs_sha256,
      origins: {
        reference: arms.reference.archive,
        candidate: arms.candidate.archive,
      },
    },
  };
}

// The canonical Python edge ID hashes a JSON tuple with ASCII escapes and spaces.
// File imports also check its digest when Web Crypto is available on the local origin.
export async function verifyIdentities(view: Comparison) {
  if (!globalThis.crypto?.subtle) return;
  const edges = new Map<string, DependencyEdge>();
  for (const row of view.rows)
    for (const side of sides)
      for (const edge of row[side].edges) edges.set(edge.id, edge);
  const entries = Array.from(edges.values()),
    encoder = new TextEncoder();
  for (let i = 0; i < entries.length; i += 64) {
    await Promise.all(
      entries.slice(i, i + 64).map(async (edge) => {
        const wire =
          "[" +
          [edge.source, edge.target, edge.kind]
            .map((v) =>
              JSON.stringify(v).replace(
                /[^\x00-\x7f]/g,
                (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"),
              ),
            )
            .join(", ") +
          "]";
        const bytes = await crypto.subtle.digest(
          "SHA-256",
          encoder.encode(wire),
        );
        const id = Array.from(new Uint8Array(bytes), (v) =>
          v.toString(16).padStart(2, "0"),
        ).join("");
        check(id === edge.id, "edge identity");
      }),
    );
  }
}
