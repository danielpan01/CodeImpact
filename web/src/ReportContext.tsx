import type { Report } from "./types";
import { useMemo } from "react";
import { coverage } from "./investigation";
import { categories, type Category, explanationCategory } from "./test-review";
import type { ReviewDecisions } from "./review-plan";
import { Icon } from "./Icon";
export type ReportOrigin =
  { kind: "file"; name: string } | { kind: "demo" | "snapshots" | "github" };
export function ReportContext({
  report,
  origin,
  decisions,
  onFilter,
}: {
  report: Report;
  origin: ReportOrigin;
  decisions: ReviewDecisions | null;
  onFilter: (category: Category) => void;
}) {
  const info = useMemo(() => coverage(report), [report]);
  const counts = useMemo(() => {
    const result = new Map<Category, number>();
    for (const r of report.recommendations) {
      const c = explanationCategory(r.reason);
      result.set(c, (result.get(c) ?? 0) + 1);
    }
    return result;
  }, [report]);
  const reviewed = Object.values(decisions ?? {}).filter(
    (d) => d === "reviewed",
  ).length;
  const total = report.recommendations.length;
  return (
    <>
      <section className="report-context" aria-label="Report context">
        <div className="context-icon">
          <Icon name={origin.kind === "file" ? "file" : "impact"} />
        </div>
        <div>
          <div className="context-meta">
            <span className="eyebrow">Change review</span>
            <span className="badge">
              {origin.kind === "file"
                ? "Opened from file"
                : origin.kind === "demo"
                  ? "Checkout demo"
                  : origin.kind === "github"
                    ? "Public GitHub PR"
                    : "Snapshot upload"}
            </span>
          </div>
          <h1 className="analysis-label">{report.label}</h1>
          {origin.kind === "file" && (
            <p className="saved-file-context">
              <bdi>{origin.name}</bdi> · Schema {report.schema_version}
              {!report.source && " · No PR provenance recorded"}
            </p>
          )}
        </div>
      </section>
      {report.source && (
        <section className="pr-source" aria-label="GitHub analysis source">
          <a href={report.source.pr_url} target="_blank" rel="noreferrer">
            {report.source.repository} #{report.source.pr_number}{" "}
            <Icon name="external" />
          </a>
          <span>{report.source.title}</span>
          <details>
            <summary>Exact analyzed revisions</summary>
            <dl>
              <dt>Before (merge base)</dt>
              <dd>
                <code>{report.source.merge_base_sha}</code>
              </dd>
              <dt>After (PR head)</dt>
              <dd>
                <code>{report.source.head_sha}</code>
              </dd>
              <dt>Target branch at retrieval</dt>
              <dd>
                <code>{report.source.base_sha}</code>
              </dd>
              <dt>Head repository</dt>
              <dd>{report.source.head_repository}</dd>
              <dt>Analyzer version</dt>
              <dd>{report.source.analyzer_version}</dd>
            </dl>
          </details>
        </section>
      )}
      <section className="review-overview" aria-label="Analysis summary">
        <div>
          <strong>{total}</strong>
          <span>
            Recommended<small>of {info.discovered} discovered</small>
          </span>
        </div>
        <div>
          <strong>{info.files}</strong>
          <span>
            Changed {info.files === 1 ? "file" : "files"}
            <small>
              {info.definitions} edited{" "}
              {info.definitions === 1 ? "definition" : "definitions"}
            </small>
          </span>
        </div>
        <div className="review-work">
          {total ? (
            <>
              <strong>
                {reviewed}/{total}
              </strong>
              <span>
                Reviewed<small>{total - reviewed} remaining</small>
              </span>
            </>
          ) : (
            <span>
              Manual review<small>No ranked tests</small>
            </span>
          )}
        </div>
        <details>
          <summary>Analysis details</summary>
          <div>
            <p>
              {info.reason} {report.stats.impacted} potentially affected symbols
              including modules. {report.stats.elapsed_ms} ms{" "}
              {origin.kind === "file"
                ? "recorded in report"
                : "measured this request"}
              .
            </p>
            <p>
              {report.warnings.length} analysis notes · {info.unparsed} files
              with parsing errors. Static discovery can miss generated or
              inherited tests. Run the full suite.
            </p>
            {!!counts.size && (
              <div
                className="overview-filters"
                role="group"
                aria-label="Filter the current queue by explanation"
              >
                {Array.from(counts, ([key, n]) => (
                  <button
                    key={key}
                    className="secondary"
                    onClick={() => onFilter(key)}
                  >
                    {categories[key]} · {n}
                  </button>
                ))}
              </div>
            )}
          </div>
        </details>
      </section>
    </>
  );
}
