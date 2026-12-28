import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
import { readComparison, parseComparison } from "../src/comparison";
import { projectionHash } from "../src/lifecycle-comparison";

function sample(name = "recover") {
  return JSON.parse(
    readFileSync(
      new URL("../src/meridian-" + name + ".json", import.meta.url),
      "utf8",
    ),
  );
}
async function open(raw: ReturnType<typeof sample>) {
  const { checksum, ...body } = raw;
  return readComparison(
    new File(
      [JSON.stringify({ ...body, checksum: await projectionHash(body) })],
      "local.json",
    ),
  );
}
test("Meridian replays both layers before filtering and preserves the original withdrawal", async () => {
  const view = await open({ ...sample(), budget: "1" });
  expect(view.experiment?.meridian).toBe(true);
  expect(view.candidate_scores.picks).toEqual(sample().study.order.slice(0, 1));
  expect(view.reference_scores.picks).toEqual([]);
  expect(
    view.rows.filter((r) =>
      r.candidate.atlas?.assumptions.includes("socket-setup-v1"),
    ),
  ).toHaveLength(4);
  const other = await open(sample("guard"));
  const cut = other.rows.find((r) => r.candidate.atlas?.action === "exclude")!;
  expect(cut.candidate.withheld).toEqual(cut.reference.witness);
  expect(cut.candidate.edges).toEqual(cut.reference.edges);
  expect(cut.candidate.rank).toBeNull();
  expect(cut.candidate.atlas?.base?.at(-2)?.phase).toBe("bypass");
});
test("rejects contradictory owners, scenarios, stops, nested references and decisions", () => {
  for (const change of [
    (s: ReturnType<typeof sample>, id: string) =>
      s.proofs[id].assumptions.push("unknown"),
    (s: ReturnType<typeof sample>, id: string) =>
      s.proofs[id].assumptions.push("socket-setup-v1"),
    (s: ReturnType<typeof sample>, id: string) => s.proofs[id].base.shift(),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].head.at(-1).symbol = id),
    (s: ReturnType<typeof sample>, id: string) =>
      (s.proofs[id].action = "exclude"),
    (s: ReturnType<typeof sample>, id: string) => (s.stops[id] = "unknown"),
    (s: ReturnType<typeof sample>) => s.prior.order.push("unexpected"),
    (s: ReturnType<typeof sample>) => (s.prior.candidate = "source"),
    (s: ReturnType<typeof sample>) => (s.candidate = "ranking"),
    (s: ReturnType<typeof sample>) => s.order.reverse(),
    (s: ReturnType<typeof sample>) => (s.stops.forged = "injected"),
    (s: ReturnType<typeof sample>) => (s.more = true),
  ]) {
    const raw = sample();
    change(raw.study, Object.keys(raw.study.proofs)[0]);
    expect(() => parseComparison(raw)).toThrow();
  }
});
test("a new checksum cannot authenticate a rewritten argument", async () => {
  const raw = sample();
  raw.study.proofs[raw.study.order[0]].reason = "Forged evidence";
  await expect(open(raw)).rejects.toThrow(/identity/);
});
test("the previous record retains the complete Prism diagnostic without Horizon substitutions", async () => {
  for (const name of ["guard", "recover"]) {
    const raw = sample(name);
    const m = await open(raw);
    const p = await open({
      ...raw,
      version: "prism-comparison-v1",
      study: raw.study.prior,
    });
    for (const row of m.rows) {
      expect(row.reference).toEqual(
        p.rows.find((r) => r.test === row.test)?.candidate,
      );
    }
  }
});
