import { RefineTests, refineActive, CoverageGaps } from "./ReviewTools";
import {
  decisionAt,
  reviewStatuses,
  type ReviewDecisions,
} from "./review-plan";
import { Fragment, useMemo, useLayoutEffect, useRef, useState } from "react";
import type { Report } from "./types";
import { Icon } from "./Icon";
import { DiscoveryScope } from "./DiscoveryScope";
import {
  categories,
  defaultTestControls,
  explanationCategory,
  rankedPool,
  reviewLimits,
  reviewTests,
  groupName,
  targetName,
  type TestControls,
} from "./test-review";

const reasonIcons = {
  conservative: "branch",
  changed: "code",
  fixture: "impact",
  resolved: "evidence",
  other: "info",
} as const;

export function TestsView({
  report,
  decisions,
  selected,
  onSelect,
  onChanges,
  controls,
  setControls,
}: {
  report: Report;
  decisions: ReviewDecisions | null;
  selected: string | null;
  onSelect: (id: string, trigger: HTMLButtonElement) => void;
  onChanges: () => void;
  controls: TestControls;
  setControls: (controls: TestControls) => void;
}) {
  const visible = useMemo(
    () => reviewTests(report.recommendations, controls, decisions ?? {}),
    [report, controls, decisions],
  );
  const total = report.recommendations.length;
  const limits = reviewLimits.filter((limit) => Number(limit) < total);
  const hasTests = report.nodes.some(
    (node) => node.kind === "test" && !report.removed.includes(node.id),
  );
  const ranks = useMemo(
    () =>
      new Map(report.recommendations.map((r, index) => [r.symbol, index + 1])),
    [report],
  );
  const counts = new Map<string, number>();
  for (const r of rankedPool(report.recommendations, controls.limit)) {
    const category = explanationCategory(r.reason);
    counts.set(category, (counts.get(category) ?? 0) + 1);
  }
  const selectedHidden =
    ranks.has(selected ?? "") && !visible.some((r) => r.symbol === selected);
  const active =
    controls.limit !== "all" ||
    controls.query !== "" ||
    controls.category !== "all" ||
    controls.sort !== "analysis" ||
    refineActive(controls);
  const selectedRow = useRef<HTMLButtonElement>(null);
  const [reveal, setReveal] = useState(0);
  useLayoutEffect(() => {
    if (reveal) selectedRow.current?.focus();
  }, [reveal]);
  if (!report.recommendations.length)
    return (
      <div className="test-list empty-tests">
        <div className="empty-state">
          <Icon name="tests" />
          <h3>{hasTests ? "No tests recommended" : "No tests discovered"}</h3>
          <p>
            {hasTests
              ? "No recommendation does not establish that tests are safe to skip."
              : "No test definitions matched discovery in the current snapshot. Look for test_ functions in test.py, test_*.py or *_test.py files."}{" "}
            Review the changed code and keep the full suite as your merge gate.
          </p>
          <button className="primary" onClick={onChanges}>
            Review changed code <Icon name="arrow" />
          </button>
          <CoverageGaps report={report} />
          <DiscoveryScope report={report} />
        </div>
      </div>
    );
  return (
    <>
      <div
        className={`test-toolbar ${limits.length ? "with-limit" : ""}`}
        role="search"
        aria-label="Filter recommended tests"
      >
        <label className="test-search">
          <span>Search tests</span>
          <input
            type="search"
            value={controls.query}
            onChange={(e) =>
              setControls({ ...controls, query: e.target.value })
            }
            placeholder="Test or file…"
          />
        </label>
        {limits.length > 0 && (
          <label>
            <span>Review limit</span>
            <select
              aria-label="Review limit"
              data-active={controls.limit !== "all"}
              aria-describedby="review-scope"
              value={controls.limit}
              onChange={(e) =>
                setControls({
                  ...controls,
                  limit: e.target.value as TestControls["limit"],
                })
              }
            >
              <option value="all">All ranks</option>
              {limits.map((k) => (
                <option key={k} value={k}>
                  Top {k}
                </option>
              ))}
            </select>
          </label>
        )}
        <label>
          <span>Explanation</span>
          <select
            aria-label="Explanation"
            value={controls.category}
            onChange={(e) =>
              setControls({
                ...controls,
                category: e.target.value as TestControls["category"],
              })
            }
          >
            <option value="all">All explanations</option>
            {Object.entries(categories)
              .filter(([key]) => counts.has(key) || key === controls.category)
              .map(([key, label]) => (
                <option key={key} value={key}>
                  {label} ({counts.get(key) ?? 0})
                </option>
              ))}
          </select>
        </label>
        <label>
          <span>Sort tests</span>
          <select
            aria-label="Sort tests"
            value={controls.sort}
            onChange={(e) =>
              setControls({
                ...controls,
                sort: e.target.value as TestControls["sort"],
              })
            }
          >
            <option value="analysis">Analysis order</option>
            <option value="name">Test name A–Z</option>
            <option value="file">File name A–Z</option>
            <option value="priority">Priority: low to high</option>
          </select>
        </label>
      </div>
      <div className="results-bar">
        <span>
          <span role="status" aria-describedby="hidden-tests">
            {visible.length} of {total} tests
          </span>
          <span id="hidden-tests"> · {total - visible.length} hidden</span>
        </span>
        <RefineTests
          report={report}
          decisions={decisions}
          controls={controls}
          onApply={setControls}
        />
        <button
          className="text-button"
          disabled={!active}
          onClick={() => setControls(defaultTestControls)}
        >
          Reset tests
        </button>
      </div>
      {selectedHidden && (
        <div className="selection-notice">
          <span>
            Selected test is outside these results. Its evidence is retained.
          </span>
          <button
            className="text-button"
            onClick={() => {
              setControls(defaultTestControls);
              setReveal((n) => n + 1);
            }}
          >
            Show selected test
          </button>
        </div>
      )}
      <div className="test-list">
        {controls.trails && (
          <div className="trace-tools">
            <p>
              Read each path from test to edit. Unselected tests can still fail.
              Run the full suite.
            </p>
            <div role="group" aria-label="Filter by evidence">
              {Object.entries(categories).map(
                ([key, label]) =>
                  counts.has(key) && (
                    <button
                      key={key}
                      aria-pressed={controls.category === key}
                      onClick={() =>
                        setControls({
                          ...controls,
                          category:
                            controls.category === key
                              ? "all"
                              : (key as TestControls["category"]),
                        })
                      }
                    >
                      {label} <b>{counts.get(key)}</b>
                    </button>
                  ),
              )}
            </div>
          </div>
        )}
        <div className="list-columns" aria-hidden="true">
          <span>Analysis rank / test / evidence</span>
          <span>Heuristic priority</span>
        </div>
        {!visible.length && (
          <div className="empty-state">
            <Icon name="tests" />
            <h3>No matching tests</h3>
            <p>
              {controls.limit === "all"
                ? "Try another test or file name, or reset the filters."
                : "Try a larger review limit or clear the filters to search all ranks."}
            </p>
            <button
              className="secondary"
              onClick={() => setControls(defaultTestControls)}
            >
              Clear filters
            </button>
          </div>
        )}
        {visible.map((r, index) => (
          <Fragment key={r.symbol}>
            {controls.group &&
              (!index ||
                groupName(r, controls.group) !==
                  groupName(visible[index - 1], controls.group)) && (
                <h3 className="test-group">{groupName(r, controls.group)}</h3>
              )}
            <button
              onKeyDown={(event) => {
                if (
                  event.altKey ||
                  event.ctrlKey ||
                  event.metaKey ||
                  event.shiftKey
                )
                  return;
                const i = {
                  ArrowDown: index + 1,
                  ArrowUp: index - 1,
                  Home: 0,
                  End: visible.length - 1,
                }[event.key];
                if (i !== undefined && i >= 0 && i < visible.length) {
                  event.preventDefault();
                  event.currentTarget
                    .closest(".test-list")
                    ?.querySelectorAll<HTMLButtonElement>(".test-row")
                    [i]?.focus();
                }
              }}
              ref={selected === r.symbol ? selectedRow : undefined}
              data-symbol={r.symbol}
              className={`test-row ${selected === r.symbol ? "selected" : ""}`}
              aria-pressed={selected === r.symbol}
              onClick={(event) => onSelect(r.symbol, event.currentTarget)}
            >
              <span className="test-order">
                <span className="visually-hidden">Analysis rank </span>
                {String(ranks.get(r.symbol)).padStart(2, "0")}
              </span>
              <span className="test-identity">
                <strong>{r.symbol.split("::")[1]}</strong>
                <code>{r.symbol.split("::")[0]}</code>
                {decisions &&
                  decisionAt(decisions, ranks.get(r.symbol)! - 1) !==
                    "pending" && (
                    <span className="plan-status">
                      {
                        reviewStatuses[
                          decisionAt(decisions, ranks.get(r.symbol)! - 1)
                        ]
                      }
                    </span>
                  )}
                <span
                  className={`reason-label ${explanationCategory(r.reason)}`}
                >
                  <Icon name={reasonIcons[explanationCategory(r.reason)]} />
                  <span>
                    {r.reason}
                    {r.distance > 0 && (
                      <>
                        {" "}
                        <span aria-hidden="true">→</span>{" "}
                        <span className="visually-hidden">
                          Changed dependency{" "}
                        </span>
                        <code>{targetName(r)}</code>
                      </>
                    )}
                    {r.path_revision === "mixed" && (
                      <span className="revision-badge mixed">
                        Mixed revisions
                      </span>
                    )}
                  </span>
                </span>
                {controls.trails && (
                  <span className="inline-trail">
                    <span>
                      {r.path_revision === "mixed"
                        ? "Incomplete across revisions"
                        : {
                            resolved:
                              "A call chain connects this test to the edit.",
                            fixture:
                              "The requested fixture depends on the edit.",
                            conservative:
                              "An import connects the files. Execution remains unproven.",
                            changed: "The test definition changed.",
                            other:
                              "Check the source before relying on this path.",
                          }[explanationCategory(r.reason)]}
                    </span>
                    {r.evidence_path.length > 1 && (
                      <code>
                        {r.evidence_path
                          .map((id) => {
                            const [path, name] = id.split("::");
                            return name === "<module>" ? path : name;
                          })
                          .join(" → ")}
                      </code>
                    )}
                  </span>
                )}
              </span>
              <span className="test-priority">
                <b>{r.score}</b>
                <small>Heuristic</small>
                <Icon name="arrow" />
              </span>
            </button>
          </Fragment>
        ))}
        <p className="list-note">
          Export report includes all {report.recommendations.length}{" "}
          recommendations in analysis order.
        </p>
        <DiscoveryScope report={report} />
      </div>
    </>
  );
}
