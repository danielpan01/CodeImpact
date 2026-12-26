// Authored browser fixtures. These are never included in the application bundle.
import { createHash } from "node:crypto";

type Span = [string, number, number];
type Edge = [string, string, string, number[][], number[][]];
const sides = ["reference", "candidate"] as const;
const controls: [string, string, number | null, number | null][] = [
  ["test_discount", "affected", null, 1],
  ["test_receipt", "affected", 1, 2],
  ["test_preview", "unaffected", 2, null],
  ["test_return", "affected", null, null],
  ["test_callback", "uncertain", 3, 3],
  ["test_custom", "unclassified", null, null],
];

export function semanticExample(
  size = controls.length,
  depth = 2,
  rankedUntil = 0,
) {
  const source = "demo/tests/test_checkout.py";
  const provider = "demo/checkout.py";
  const target = provider + "::apply";
  const edges = () => ({
    source: "semantic-flow-v1" as string | null,
    edges: {} as Record<string, Edge>,
  });
  const evidence = { reference: edges(), candidate: edges() };
  const rows = Array.from({ length: size }, (_, index) => {
    const [name, label, left, right] = controls[index] ?? [
      "test_line_" + index,
      index % 9 === 0 ? "affected" : "unaffected",
      index < rankedUntil ? index - 2 : null,
      index < rankedUntil ? index - 2 : null,
    ];
    const test = source + "::" + name;
    function detail(side: (typeof sides)[number], rank: number | null) {
      const withheld = side === "candidate" && index === 2;
      const active = rank !== null || withheld;
      const path = [
        test,
        ...Array.from(
          { length: index === 0 ? depth - 2 : 0 },
          (_, i) => provider + "::step_" + i,
        ),
        target,
      ];
      const links = !active
        ? []
        : path.slice(1).map((to, i) => {
            const from = path[i];
            const kind = i === 0 && index === 2 ? "module" : "call";
            const id = createHash("sha256")
              .update(
                JSON.stringify([from, to, kind]).replaceAll('","', '", "'),
              )
              .digest("hex");
            evidence[side].edges[id] = [
              from,
              kind,
              to,
              [[5, 5, 10, 14]],
              [[6, 6, 10, 18]],
            ];
            return id;
          });
      const rec = {
        symbol: test,
        score: index === 2 ? 40 : 80,
        reason:
          index === 2
            ? "Conservative module/import dependency"
            : "Resolved call path",
        distance: path.length - 1,
        kind: index === 2 ? "conservative" : "resolved",
        evidence_path: path,
        evidence_edges: links,
        path_revision: "both",
      };
      const decided =
        side === "candidate" && (index === 0 || withheld || index === 4);
      return {
        rank,
        witness: rank !== null ? rec : null,
        withheld: withheld ? rec : null,
        decision: decided
          ? {
              action: withheld ? "remove" : index === 4 ? "retain" : "add",
              kind: "receiver",
              reason: withheld
                ? "Preview returns before the changed operation."
                : index === 4
                  ? "Callback invocation is unresolved."
                  : "The bound checkout method reaches the changed discount rule.",
              operations: {
                base: { operation: [provider, 11, 12] as Span },
                head: { operation: [provider, 15, 17] as Span },
              },
            }
          : null,
      };
    }
    return {
      test,
      label,
      direct: false,
      status: right
        ? left
          ? "remains"
          : "enters"
        : left
          ? "exits"
          : "outside",
      reference: detail("reference", left),
      candidate: detail("candidate", right),
    };
  });
  return {
    version: "semantic-comparison-v1",
    review: "draft",
    repository: "demo/checkout",
    case: "checkout",
    population: "authored",
    reference: "receivers",
    candidate: "combined",
    pool: "unchanged",
    budget: "all",
    provenance: {
      inputs_sha256: "b".repeat(64),
      base: "a".repeat(64),
      head: "d".repeat(64),
      files: {
        [source]: { base: 50, head: 50 },
        [provider]: { base: 30, head: 32 },
      },
    },
    evidence,
    targets: size ? { [target]: { base: [10, 14], head: [10, 18] } } : {},
    rows,
    budget_scores: counts(rows),
  };
}

export function counts(
  rows: {
    label: string;
    reference: { rank: number | null };
    candidate: { rank: number | null };
  }[],
) {
  const total = rows.filter((r) => r.label === "affected").length;
  return Object.fromEntries(
    sides.map((side) => [
      side,
      Object.fromEntries(
        [1, 3, 5, 10, "all"].map((k) => {
          const chosen = rows.filter(
            (r) =>
              r[side].rank !== null &&
              (k === "all" || r[side].rank! <= Number(k)),
          );
          const hits = (label: string) =>
            chosen.filter((row) => row.label === label).length;
          return [
            k,
            {
              picked: chosen.length,
              affected: hits("affected"),
              unaffected: hits("unaffected"),
              uncertain: hits("uncertain"),
              unclassified: hits("unclassified"),
              missed: total - hits("affected"),
              unused: k === "all" ? 0 : Number(k) - chosen.length,
            },
          ];
        }),
      ),
    ]),
  );
}
