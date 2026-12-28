// Node 24 strips types. Resolve the same relative imports Vite resolves in
// src. No build output or uploaded data participates in module resolution.
import { registerHooks } from "node:module";
const root = new URL("../src/", import.meta.url).href;
registerHooks({
  resolve(specifier, ctx, next) {
    const local =
      ctx.parentURL?.startsWith(root) && /^\.\/[\w-]+$/.test(specifier);
    return next(local ? specifier + ".ts" : specifier, ctx);
  },
});
const { readComparison } = await import("../src/comparison.ts");
const stats = {
  files: 0,
  rows: 0,
  missing: 0,
  traces: 0,
  maxBytes: 0,
  readerMs: 0,
};
const seen = new Set();
const limit = 8 * 1024 * 1024;
let pending = [],
  size = 0;
for await (const chunk of process.stdin) {
  let offset = 0;
  while (offset < chunk.length) {
    const end = chunk.indexOf(10, offset);
    const part = chunk.subarray(offset, end < 0 ? chunk.length : end + 1);
    if ((size += part.length) > limit) throw new Error("Oversized comparison");
    pending.push(part);
    if (end < 0) break;
    const f = new File(pending, "review.json");
    const start = performance.now();
    const row = await readComparison(f);
    stats.readerMs += performance.now() - start;
    const key = JSON.stringify([
      row.experiment.prism
        ? "prism"
        : row.experiment.horizon
          ? "horizon"
          : row.experiment.atlas
            ? "atlas"
            : !!row.experiment.lifecycle,
      row.case,
      row.pool,
      row.budget,
      row.reference,
      row.candidate,
    ]);
    if (seen.has(key) || seen.size >= 50000)
      throw new Error("Duplicate or excessive comparison");
    seen.add(key);
    stats.files++;
    stats.rows += row.rows.length;
    stats.missing += Object.values(row.experiment.origins).filter(
      (s) => s === null,
    ).length;
    stats.traces += row.rows.reduce(
      (n, r) =>
        n +
        Number(!!r.reference.lifecycle || !!r.reference.atlas) +
        Number(!!r.candidate.lifecycle || !!r.candidate.atlas),
      0,
    );
    stats.maxBytes = Math.max(f.size, stats.maxBytes);
    offset = end + 1;
    size = 0;
    pending = [];
  }
}
if (size || !stats.files) throw new Error("Incomplete comparison stream");
console.log(JSON.stringify(stats));
