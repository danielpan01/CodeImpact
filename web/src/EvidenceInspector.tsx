import { useMemo, type RefObject } from "react";
import type {
  DependencyEdge,
  Recommendation,
  Report,
  SourceRange,
} from "./types";
import { explanationCategory } from "./test-review";
import { EdgeEvidence, PathRevision } from "./Evidence";
import { References } from "./ReviewTools";
import { Icon } from "./Icon";

function lines(range: SourceRange | null) {
  if (!range) return "—";
  return range.line === range.end_line
    ? `L${range.line}`
    : `L${range.line}–${range.end_line}`;
}

function ChangeSummary({
  report,
  recommendation,
}: {
  report: Report;
  recommendation: Recommendation;
}) {
  const target = recommendation.evidence_path.at(-1);
  const change = report.changes.find((item) => item.symbol === target);
  const category = explanationCategory(recommendation.reason);
  const explanation = {
    conservative:
      "A module or import connects this test to the change. It does not establish that the test runs the edited code.",
    changed: null,
    fixture:
      "This test requests a fixture whose setup depends on the changed definition.",
    resolved: null,
    other: "Inspect the source locations in the trail below.",
  };
  return (
    <div className="recommendation-reason">
      <span className="eyebrow">Why this test</span>
      <h4>{recommendation.reason}</h4>
      {explanation[category] && <p>{explanation[category]}</p>}
      <PathRevision recommendation={recommendation} />
      {change && (
        <div className="change-summary">
          <span>
            {change.status} {category === "changed" ? "test" : "dependency"}
          </span>
          <code>
            {change.symbol.endsWith("::<module>") ? change.path : change.symbol}
          </code>
          <small>
            Before {lines(change.before)} · After {lines(change.after)}
          </small>
        </div>
      )}
    </div>
  );
}

function ReviewAssumptions({
  recommendation,
  edges,
}: {
  recommendation: Recommendation;
  edges: Map<string, DependencyEdge>;
}) {
  const kinds = recommendation.evidence_edges.map((id) => edges.get(id)?.kind);
  const calls = kinds.filter((k) => k === "call").length;
  const fixture = kinds.includes("fixture");
  const imported = kinds.includes("module") || kinds.includes("import");
  return (
    <details className="review-assumptions">
      <summary>Review assumptions</summary>
      {!kinds.length && (
        <p>
          This test changed directly. Check its assertions and whether
          collection rules still include it.
        </p>
      )}
      {imported && (
        <p>
          <b>Import and initialization.</b> Loading a module can run its
          top-level code. A module link alone cannot show that an edited
          function runs.
        </p>
      )}
      {fixture && (
        <p>
          <b>Fixture setup.</b> A fixture request can establish setup. If it
          returns a callable, check for a separate invocation in the test.
        </p>
      )}
      {calls > 0 && (
        <p>
          <b>
            {calls} call {calls === 1 ? "link" : "links"}.
          </b>{" "}
          Static links identify possible calls. Check receiver identity,
          arguments and branch conditions before assuming a particular line
          runs.
        </p>
      )}
      {recommendation.path_revision === "mixed" && (
        <p>
          Check the two revisions separately. No single snapshot contains the
          entire path.
        </p>
      )}
      {recommendation.path_revision === "before" && (
        <p>
          This path is historical. Check how removing or replacing the
          dependency affects its callers.
        </p>
      )}
    </details>
  );
}

export function EvidenceInspector({
  trace,
  report,
  selected,
  openCode,
  onBack,
  headingRef,
  focusPath,
}: {
  trace: boolean;
  report: Report;
  selected: string | null;
  openCode: (id: string) => void;
  onBack: () => void;
  headingRef: RefObject<HTMLHeadingElement | null>;
  focusPath: (id: string) => void;
}) {
  const symbol = report.nodes.find((n) => n.id === selected);
  const recommendation = report.recommendations.find(
    (r) => r.symbol === selected,
  );
  const edgesById = useMemo(
    () => new Map(report.edges.map((e) => [e.id, e])),
    [report],
  );
  return (
    <aside className="detail-panel" aria-label="Evidence inspector">
      <div className="inspector-heading">
        <h2 ref={headingRef} tabIndex={-1}>
          <Icon name="evidence" /> Evidence
        </h2>
        <button className="secondary evidence-back" onClick={onBack}>
          <Icon name="back" /> Back to results
        </button>
      </div>
      <div className="inspector-scroll" key={selected}>
        {symbol ? (
          <div className="detail-content">
            <span className="eyebrow">Selected {symbol.kind}</span>
            <h3>{symbol.name}</h3>
            <code className="symbol-location">
              {symbol.path}:{symbol.line}
            </code>
            {recommendation ? (
              <>
                <ChangeSummary
                  report={report}
                  recommendation={recommendation}
                />
                <button
                  className="primary open-code"
                  onClick={() => openCode(recommendation.evidence_path.at(-1)!)}
                >
                  Open changed code <Icon name="arrow" />
                </button>
                <button
                  className="secondary focus-path-link"
                  onClick={() => focusPath(recommendation.symbol)}
                >
                  <Icon name="map" /> Focus path in Map
                </button>
                <References report={report} test={recommendation} />
                <h4 className="trail-heading">
                  Dependency trail{" "}
                  <small>
                    {recommendation.evidence_path.length}{" "}
                    {recommendation.evidence_path.length === 1
                      ? "symbol · direct edit"
                      : "symbols · test → changed dependency"}
                  </small>
                </h4>
                <ol className="evidence-path">
                  {recommendation.evidence_path.map((id, i) => (
                    <li key={id}>
                      <span className="trail-step" aria-hidden="true">
                        {String(i + 1).padStart(2, "0")}
                      </span>
                      <span className="trail-role">
                        {i === 0
                          ? recommendation.distance
                            ? "Test"
                            : "Changed test"
                          : i === recommendation.evidence_path.length - 1
                            ? "Changed dependency"
                            : "Depends on"}
                      </span>
                      <strong>{id.split("::")[1]}</strong>
                      <small>{id.split("::")[0]}</small>
                      {edgesById.get(recommendation.evidence_edges[i]) && (
                        <EdgeEvidence
                          edge={edgesById.get(
                            recommendation.evidence_edges[i],
                          )!}
                        />
                      )}
                    </li>
                  ))}
                </ol>
                <div className="risk-score">
                  <span>
                    Heuristic priority{" "}
                    <small>Review priority, not failure probability</small>
                  </span>
                  <strong>
                    {recommendation.score}
                    <small>/100</small>
                  </strong>
                </div>
                {trace && (
                  <ReviewAssumptions
                    recommendation={recommendation}
                    edges={edgesById}
                  />
                )}
              </>
            ) : (
              <>
                <p>
                  {report.changed.includes(symbol.id)
                    ? "This symbol changed between snapshots."
                    : report.impacted.includes(symbol.id)
                      ? "A dependency path reaches a changed symbol."
                      : "No path to a changed symbol was found in this static graph."}
                </p>
                {report.changed.includes(symbol.id) && (
                  <button
                    className="primary"
                    onClick={() => openCode(symbol.id)}
                  >
                    Open changed code <Icon name="arrow" />
                  </button>
                )}
                <h4>Outgoing evidence</h4>
                {report.edges
                  .filter((e) => e.source === symbol.id)
                  .map((e) => (
                    <EdgeEvidence edge={e} key={e.id} />
                  ))}
              </>
            )}
          </div>
        ) : (
          <div className="empty-state">
            <Icon name="evidence" />
            <h3>Select a test or symbol</h3>
            <p>
              Inspect its explanation, dependency trail and source evidence
              here.
            </p>
          </div>
        )}
      </div>
      <div className="confidence-note">
        <Icon name="shield" /> Static evidence guides review. Keep the full test
        suite as your merge gate.
      </div>
    </aside>
  );
}
