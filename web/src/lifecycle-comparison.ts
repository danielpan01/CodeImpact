// Strict extension of the compact semantic receipt. Metadata can establish
// internal consistency only. Verify provenance against the frozen Python study.
import {
  member,
  positive,
  record,
  requireValid as check,
  sameData,
  sides,
  symbol,
  text,
  maxRows,
  type Comparison,
  type ComparisonRow,
  type Decision,
  type Location,
} from "./comparison-rules";

// "authored" is already the name of a measured historical population.
export function isIllustration({ experiment }: Comparison) {
  return !!experiment?.lifecycle && experiment.population === "illustration";
}

export const driver = {
  id: "pytest-json-v1",
  sha256: "d0732d042a1c24ef311aaebccbbbf67a0565d521b5262b95fc758c229601548b",
  pytest: "7.4.4",
  pluggy: "1.3.0",
  xdist: "3.5.0",
  metadata: "3.1.1",
};
const slices =
  "fixtures closures setup receiver inherited constructor driver inputs sentinel membership fields bypass strengthening".split(
    " ",
  );
const features =
  "calls closures constructor fixtures inherited receiver setup".split(" ");
const rules = new Set([
  "dependencies",
  ...slices.filter((s) => !["strengthening", "bypass"].includes(s)),
]);

// Independently check the decision against the chosen slice. Engine names
// are meaningful even if an attacker recomputes the file checksum.
function applies(engine: string, d: Decision, raw: unknown) {
  check(
    rules.has(d.kind) &&
      Array.isArray(raw) &&
      raw.length <= features.length &&
      raw.every((v, i) => features.includes(v) && (!i || v > raw[i - 1])) &&
      (!raw.length || (d.kind !== "driver" && d.action !== "retain")),
    "mechanism features",
  );
  if (["combined", "dependencies", "priority", "evidence"].includes(engine))
    return true;
  if (engine === "source") return d.kind !== "driver" || d.action === "retain";
  if (engine === "ranking") return false;
  const effects = new Set([d.kind, ...raw]);
  if (d.action === "remove") effects.add("bypass");
  if (d.action === "upgrade") effects.add("strengthening");
  if (engine.startsWith("without_")) return !effects.has(engine.slice(8));
  return effects.has(engine);
}

export const lifecycleReleases: Record<string, string> = {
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
  semantic: "semantic-flow-v1",
  ...Object.fromEntries(
    [
      ..."source priority dependencies ranking evidence combined".split(" "),
      ...slices,
      ...slices.map((name) => "without_" + name),
    ].map((name) => [name, "lifecycle-flow-v1"]),
  ),
};

export const transitions = {
  test: "Test definition",
  fixture: "Fixture request",
  setup: "Setup",
  return: "Return value",
  invoke: "Invocation",
  constructor: "Constructor",
  method: "Method call",
  argument: "Argument",
  branch: "Branch",
  registration: "Registration",
  driver: "Conditional delivery",
  operation: "Changed operation",
  teardown: "Teardown",
  bypass: "Bypass",
  alias: "Binding",
  field: "Field",
  exception: "Exception",
};
const revisions = ["base", "head"] as const;
type Revision = (typeof revisions)[number];
export type Step = {
  symbol: string;
  site: Location;
  kind: keyof typeof transitions;
  detail: string;
  excerpt: string | null;
};
export type Trace = {
  contract: typeof driver | null;
  features: string[];
  base: Step[];
  head: Step[];
};

type Locate = (
  path: string,
  rev: Revision,
  start: unknown,
  end: unknown,
) => unknown;
const fields = (obj: unknown, keys: string[]): obj is Record<string, unknown> =>
  record(obj) &&
  Object.keys(obj).length === keys.length &&
  keys.every((k) => Object.hasOwn(obj, k));

export function attachLifecycle(
  input: Record<string, unknown>,
  rows: ComparisonRow[],
  locate: Locate,
) {
  const table = input.lifecycle;
  check(
    typeof input.checksum === "string" &&
      /^[0-9a-f]{64}$/.test(input.checksum) &&
      fields(table, ["definitions", ...sides]) &&
      record(table.definitions),
    "lifecycle fields",
  );
  const bounds = new Map<string, [number, number]>();
  check(
    Object.keys(table.definitions).length <= 2 * maxRows,
    "definition count",
  );
  for (const [sid, range] of Object.entries(table.definitions)) {
    check(
      symbol(sid) && record(range) && Object.keys(range).length > 0,
      "definition",
    );
    for (const [rev, coords] of Object.entries(range)) {
      check(
        member(revisions, rev) &&
          Array.isArray(coords) &&
          coords.length === 2 &&
          positive(coords[0]) &&
          positive(coords[1]),
        "definition range",
      );
      locate(sid.split("::")[0], rev, coords[0], coords[1]);
      bounds.set(rev + sid, [coords[0], coords[1]]);
    }
  }
  const seen = new Set<string>();
  function inside(
    sid: string,
    rev: Revision,
    a: number,
    b: number,
    exact = false,
  ) {
    const pair = bounds.get(rev + sid);
    check(
      pair &&
        pair[0] <= a &&
        a <= b &&
        b <= pair[1] &&
        (!exact || (pair[0] === a && pair[1] === b)),
      "detached definition range",
    );
    seen.add(rev + sid);
  }
  const consumed = new Set<string>();
  for (const row of rows) {
    check(bounds.has("head" + row.test), "missing test definition");
    seen.add("head" + row.test);
    for (const side of sides) {
      const detail = row[side];
      for (const rev of revisions) {
        const range = detail.target?.[rev];
        const target = (detail.witness ?? detail.withheld)?.evidence_path.at(
          -1,
        );
        if (target && range) inside(target, rev, range[1], range[2], true);
      }
      for (const edge of detail.edges) {
        const key = side + edge.id;
        if (consumed.has(key)) continue;
        consumed.add(key);
        for (const rev of revisions)
          for (const { location: a, target_location: b } of rev === "base"
            ? edge.before
            : edge.after) {
            inside(edge.source, rev, a.line, a.end_line);
            inside(edge.target, rev, b.line, b.end_line, true);
          }
      }
    }
  }
  for (const side of sides) {
    const traces = table[side];
    const engine = String(input[side]);
    const current = lifecycleReleases[engine] === "lifecycle-flow-v1";
    check(record(traces), "lifecycle evidence");
    let count = 0;
    for (const row of rows) {
      const detail = row[side],
        decision = detail.decision;
      if (!Object.hasOwn(traces, row.test)) {
        if (current && decision?.kind === "restored") {
          // Before any slice runs, an eager-annotation veto can reactivate a
          // previously withheld import. It never establishes a resolved call.
          check(
            decision.action === "retain" &&
              detail.witness?.path_revision === "both" &&
              detail.witness.reason ===
                "Conservative module/import dependency" &&
              revisions.every((rev) => fields(detail.operations[rev], [])),
            "fallback restoration",
          );
          const other = side === "reference" ? "candidate" : "reference";
          if (input[other] === "semantic") {
            const prior = row[other];
            check(
              prior.decision?.action === "remove" &&
                prior.decision.kind === "isolation" &&
                sameData(prior.withheld, detail.witness) &&
                sameData(prior.edges, detail.edges),
              "restoration history",
            );
          }
          continue;
        }
        if (current && decision?.kind === "prerequisite") {
          check(
            input[side] !== "source" &&
              decision.action === "add" &&
              detail.witness?.path_revision === "both" &&
              detail.witness.reason === "Resolved call path" &&
              Object.keys(detail.operations.base).length &&
              Object.keys(detail.operations.head).length,
            "inherited prerequisite",
          );
          detail.inherited = true;
          continue;
        }
        check(
          !current ||
            !decision ||
            (decision.action === "retain" && applies(engine, decision, [])),
          "missing lifecycle trace",
        );
        if (current && decision) {
          const keys = Object.keys(detail.operations.base).length
            ? ["unsupported_step"]
            : [];
          check(
            revisions.every((rev) => fields(detail.operations[rev], keys)),
            "unsupported step",
          );
        }
        continue;
      }
      const proof = traces[row.test],
        witness = detail.witness ?? detail.withheld;
      check(
        current &&
          decision &&
          witness &&
          fields(proof, ["contract", "features", "base", "head"]) &&
          member(["add", "upgrade", "remove"], decision.action) &&
          applies(engine, decision, proof.features) &&
          (decision.action !== "remove" ||
            (witness.reason === "Conservative module/import dependency" &&
              witness.path_revision === "both")) &&
          (decision.kind === "driver"
            ? decision.action === "add" && sameData(proof.contract, driver)
            : proof.contract === null),
        "lifecycle contract",
      );
      const previous = side === "reference" ? "candidate" : "reference";
      if (input[previous] === "semantic") {
        const prior = row[previous];
        check(
          decision.action === "add"
            ? prior.rank === null
            : prior.witness?.reason === "Conservative module/import dependency",
          "semantic predecessor",
        );
        if (decision.action === "remove")
          check(
            sameData(prior.witness, detail.withheld) &&
              sameData(prior.edges, detail.edges),
            "withheld fallback",
          );
      }
      count++;
      const trace: Trace = {
        contract: proof.contract ? driver : null,
        features: proof.features as string[],
        base: [],
        head: [],
      };
      for (const rev of revisions) {
        const raw = proof[rev],
          steps = trace[rev];
        check(
          Array.isArray(raw) && raw.length >= 3 && raw.length <= 14,
          "lifecycle length",
        );
        for (const [i, s] of raw.entries()) {
          check(
            fields(s, ["symbol", "site", "kind", "detail", "excerpt"]) &&
              symbol(s.symbol) &&
              text(s.detail) &&
              [...s.detail].length <= 240 &&
              (s.excerpt === null ||
                (text(s.excerpt) && [...s.excerpt].length <= 240)) &&
              member(Object.keys(transitions), s.kind) &&
              Array.isArray(s.site) &&
              s.site.length === 3 &&
              s.site[0] === s.symbol.split("::")[0] &&
              positive(s.site[1]) &&
              positive(s.site[2]),
            "lifecycle step",
          );
          check(
            (s.kind === "test") === (i === 0) &&
              (s.kind === "operation") === (i === raw.length - 1),
            "lifecycle sequence",
          );
          inside(s.symbol, rev, s.site[1], s.site[2]);
          steps.push({
            kind: s.kind as Step["kind"],
            symbol: s.symbol,
            site: [s.site[0], s.site[1], s.site[2]],
            detail: s.detail,
            excerpt: s.excerpt,
          });
        }
        const last = steps.at(-1)!;
        check(
          steps[0].symbol === row.test &&
            last.symbol !== row.test &&
            !last.symbol.endsWith("::<module>") &&
            steps.some((s) => s.kind === "driver") === !!trace.contract &&
            sameData(detail.operations[rev], {
              operation: last.site,
              definition: [last.site[0], ...bounds.get(rev + last.symbol)!],
            }),
          "lifecycle operation",
        );
        if (decision.action === "add" || decision.action === "upgrade") {
          const path = witness.evidence_path;
          const linked = new Set(steps.map((s) => s.symbol));
          check(
            witness.path_revision === "both" &&
              last.symbol === path.at(-1) &&
              path.every((id) => linked.has(id)),
            "lifecycle witness",
          );
          if (detail.edges[0]?.kind === "fixture")
            check(
              steps.some((s) => s.kind === "fixture" && s.symbol === path[1]),
              "fixture binding",
            );
        }
      }
      check(
        trace.base.at(-1)!.symbol === trace.head.at(-1)!.symbol,
        "conflicting lifecycle targets",
      );
      detail.lifecycle = trace;
    }
    check(Object.keys(traces).length === count, "unexpected lifecycle proof");
  }
  check(seen.size === bounds.size, "unused definition");
  if (input.reference === input.candidate)
    check(sameData(table.reference, table.candidate), "same engine lifecycle");
}

// Python orders identifiers by Unicode code point, including non-BMP names.
export function compareIdentifiers(a: string, b: string) {
  const left = Array.from(a),
    right = Array.from(b);
  for (let i = 0; i < Math.min(left.length, right.length); i++) {
    if (left[i] !== right[i])
      return left[i].codePointAt(0)! - right[i].codePointAt(0)!;
  }
  return left.length - right.length;
}

// Mirror Python's sorted, ASCII compact JSON. Never trust a self-supplied
// digest as proof of authorship. Source and receipt authentication stay offline.
function canonical(value: unknown, depth = 0): string {
  check(depth < 32, "checksum depth");
  if (Array.isArray(value))
    return "[" + value.map((v) => canonical(v, depth + 1)).join(",") + "]";
  if (record(value)) {
    const keys = Object.keys(value).sort(compareIdentifiers);
    return (
      "{" +
      keys
        .map((k) => JSON.stringify(k) + ":" + canonical(value[k], depth + 1))
        .join(",") +
      "}"
    );
  }
  return JSON.stringify(value);
}

export async function projectionHash(input: Record<string, unknown>) {
  check(
    globalThis.crypto?.subtle,
    "checksum support. Open the dashboard on localhost",
  );
  const wire =
    canonical(input).replace(
      /[^\x00-\x7e]/g,
      (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"),
    ) + "\n";
  const digest = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(wire),
  );
  return Array.from(new Uint8Array(digest), (v) =>
    v.toString(16).padStart(2, "0"),
  ).join("");
}

export async function verifyLifecycle(raw: Record<string, unknown>) {
  const { checksum, ...input } = raw;
  check((await projectionHash(input)) === checksum, "checksum");
}
