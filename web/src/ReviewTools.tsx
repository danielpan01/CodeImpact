import { useLayoutEffect, useMemo, useRef, useState } from "react";
import type { Recommendation, Report } from "./types";
import {
  reviewStatuses,
  downloadFile,
  type ReviewDecisions,
} from "./review-plan";
import {
  checklist,
  manifest,
  sourceReferences,
  coverage,
} from "./investigation";
import { type TestControls, reviewTests } from "./test-review";
import { Icon } from "./Icon";

export function CopyButton({
  label,
  read,
  disabled = false,
}: {
  label: string;
  read: () => string;
  disabled?: boolean;
}) {
  const [state, setState] = useState<"ready" | "manual" | "copied">("ready");
  const fallback = useRef<HTMLTextAreaElement>(null);
  useLayoutEffect(() => {
    if (state !== "manual") return;
    fallback.current?.focus();
    fallback.current?.select();
  }, [state]);
  return (
    <span className="copy-tool" data-state={state}>
      <button
        className="text-button"
        disabled={disabled}
        onClick={async () => {
          setState("ready");
          try {
            await navigator.clipboard.writeText(read());
            setState("copied");
          } catch {
            setState("manual");
          }
        }}
      >
        {label}
      </button>
      {state === "copied" && <span role="status">Copied</span>}
      {state === "manual" && (
        <>
          <span role="status">Clipboard unavailable. Copy the text below.</span>
          <textarea
            readOnly
            rows={3}
            ref={fallback}
            aria-label={label + " manually"}
            value={read()}
          />
        </>
      )}
    </span>
  );
}

export function References({
  report,
  test,
}: {
  report: Report;
  test: Recommendation;
}) {
  return (
    <details className="copy-references">
      <summary>Copy references</summary>
      <code>{test.symbol}</code>
      <div>
        <CopyButton label="Copy test ID" read={() => test.symbol} />
        <CopyButton
          label="Copy path"
          read={() => test.evidence_path.join(" → ")}
        />
        <CopyButton
          label="Copy locations"
          read={() => sourceReferences(report, test)}
        />
      </div>
    </details>
  );
}

export function ReviewChecklist({
  report,
  test,
}: {
  report: Report;
  test: Recommendation;
}) {
  return (
    <details className="review-checklist">
      <summary>Review checklist</summary>
      <small>
        Temporary notes for this selection. Mark the review separately.
      </small>
      {checklist(report, test).map((line) => (
        <label key={line}>
          <input type="checkbox" />
          <span>{line}</span>
        </label>
      ))}
    </details>
  );
}

export function CoverageGaps({ report }: { report: Report }) {
  const facts = coverage(report);
  return (
    <section className="coverage-gaps" aria-label="Coverage gaps">
      <strong>
        {facts.discovered} discovered · {facts.definitions} changed{" "}
        {facts.definitions === 1 ? "definition" : "definitions"}
      </strong>
      {facts.discovered > 0 && <p>{facts.reason}</p>}
      {facts.unparsed > 0 && (
        <p>
          Parsing failed in {facts.unparsed}{" "}
          {facts.unparsed === 1 ? "file" : "files"}. Check the original
          snapshots before relying on the graph.
        </p>
      )}
      {report.warnings.length > 0 && (
        <p>
          Read the {report.warnings.length} analysis{" "}
          {report.warnings.length === 1 ? "note" : "notes"} below for recorded
          limitations.
        </p>
      )}
    </section>
  );
}

export function refineActive(c: TestControls) {
  return !!(c.dependency || c.file || c.gap || c.group || c.plan);
}

export function RefineTests({
  report,
  controls,
  decisions,
  onApply,
}: {
  report: Report;
  controls: TestControls;
  decisions: ReviewDecisions | null;
  onApply: (value: TestControls) => void;
}) {
  const [draft, setDraft] = useState<TestControls | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const launch = useRef<HTMLButtonElement>(null);
  const files = useMemo(
    () => [...new Set(report.changes.map((c) => c.path))].sort(),
    [report],
  );
  const active = refineActive(controls);
  const result = draft
    ? reviewTests(report.recommendations, draft, decisions ?? {})
    : [];
  useLayoutEffect(() => {
    if (draft && !dialog.current?.open) dialog.current?.showModal();
  }, [draft]);
  return (
    <>
      <button
        className="text-button refine-button"
        ref={launch}
        aria-label="Refine tests"
        aria-haspopup="dialog"
        data-active={active}
        onClick={() => setDraft(controls)}
      >
        <Icon name="tests" /> Refine{active && " •"}
      </button>
      <dialog
        ref={dialog}
        aria-labelledby="refine-test-title"
        className="refine-dialog"
        onClose={() => {
          setDraft(null);
          launch.current?.focus();
        }}
        onKeyDown={(e) => {
          if (e.key === "Escape") e.stopPropagation();
        }}
      >
        {draft && (
          <form
            onSubmit={(e) => {
              e.preventDefault();
              onApply(draft);
              dialog.current?.close();
            }}
          >
            <header>
              <h2 id="refine-test-title">Refine tests</h2>
              <button
                type="button"
                className="icon-button"
                aria-label="Close filters"
                onClick={() => dialog.current?.close()}
              >
                <Icon name="close" />
              </button>
            </header>
            <p>
              Within your current search, explanation and rank limit. The
              analysis order stays intact.
            </p>
            <div className="refine-fields">
              <label>
                Search dependency
                <input
                  type="search"
                  placeholder="Symbol or path in the evidence"
                  value={draft.dependency ?? ""}
                  onChange={(e) =>
                    setDraft({ ...draft, dependency: e.target.value })
                  }
                />
              </label>
              <label>
                Changed file
                <select
                  aria-label="Changed file"
                  value={draft.file ?? ""}
                  onChange={(e) => setDraft({ ...draft, file: e.target.value })}
                >
                  <option value="">Any changed file</option>
                  {files.map((path) => (
                    <option key={path}>{path}</option>
                  ))}
                </select>
              </label>
              <label>
                Plan status
                <select
                  aria-label="Plan status"
                  disabled={!decisions}
                  value={draft.plan ?? ""}
                  onChange={(e) =>
                    setDraft({
                      ...draft,
                      plan: e.target.value as TestControls["plan"],
                    })
                  }
                >
                  <option value="">Any status</option>
                  {Object.entries(reviewStatuses).map(([id, status]) => (
                    <option key={id} value={id}>
                      {status}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Review question
                <select
                  aria-label="Review question"
                  value={draft.gap ?? ""}
                  onChange={(e) =>
                    setDraft({
                      ...draft,
                      gap: e.target.value as TestControls["gap"],
                    })
                  }
                >
                  <option value="">All paths</option>
                  <option value="mixed">Mixed revisions</option>
                  <option value="conservative">Import or initialization</option>
                  <option value="fixture">Fixture setup</option>
                  <option value="single">Only one revision</option>
                </select>
              </label>
              <label>
                Group results
                <select
                  aria-label="Group results"
                  value={draft.group ?? ""}
                  onChange={(e) =>
                    setDraft({
                      ...draft,
                      group: e.target.value as TestControls["group"],
                    })
                  }
                >
                  <option value="">No grouping</option>
                  <option value="file">Test file</option>
                  <option value="target">Changed symbol</option>
                </select>
              </label>
            </div>
            <div className="refine-summary">
              <strong role="status">
                {result.length} of {report.recommendations.length} tests
              </strong>
              <button
                type="button"
                className="text-button"
                onClick={() =>
                  setDraft({
                    ...draft,
                    group: "",
                    file: "",
                    dependency: "",
                    gap: "",
                    plan: "",
                  })
                }
              >
                Clear refinements
              </button>
            </div>
            <p>
              Export these test IDs, original ranks and review states for manual
              review. Keep the full test suite as your merge gate.
            </p>
            <div className="refine-actions">
              <button
                className="secondary"
                type="button"
                disabled={!result.length || !decisions}
                onClick={() =>
                  downloadFile(
                    "codeimpact-selection.json",
                    JSON.stringify(
                      manifest(report, result, decisions ?? {}),
                      null,
                      2,
                    ),
                    "application/json",
                  )
                }
              >
                <Icon name="download" />
                Download manifest
              </button>
              <button className="primary" type="submit">
                Apply filters
              </button>
            </div>
          </form>
        )}
      </dialog>
    </>
  );
}
