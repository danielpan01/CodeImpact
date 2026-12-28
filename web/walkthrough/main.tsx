import { StrictMode, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import "@xyflow/react/dist/style.css";
import "../src/style.css";
import "../src/review-tools.css";
import { WorkspaceHeader } from "../src/WorkspaceHeader";
import { ReviewWorkspace, type ReviewNavigation } from "../src/ReviewWorkspace";
import { ReviewPlan } from "../src/ReviewPlan";
import { CopyButton } from "../src/ReviewTools";
import { AnalysisDiagnostics } from "../src/AnalysisDiagnostics";
import { Icon } from "../src/Icon";
import { useTheme } from "../src/theme";
import { coverage } from "../src/investigation";
import { reviewRevisions, type ReviewDecisions } from "../src/review-plan";
import type { Report } from "../src/types";
import { cases, chooseCase, loadRecording } from "./catalog";
import "./walkthrough.css";

// Links are real page navigations. Each document owns exactly one report,
// with no listener that can apply a previous request to a later case.
const { example, unknown } = chooseCase(location.search);
const link = new URL(`?case=${example.id}`, location.href).href;
document.title = `${example.title} · CodeImpact recorded analysis`;

function Walkthrough({ report }: { report: Report | null }) {
  const theme = useTheme();
  const viewer = useRef<ReviewNavigation>(null);
  const [decisions, setDecisions] = useState<ReviewDecisions | null>(null);
  const pick = report?.recommendations.find((r) => r.symbol === example.test);
  const path = example.change.split("::")[0];
  const file = report?.source_files.find((f) => f.path === path);
  return (
    <div className="app-shell recorded">
      <a className="skip-link" href="#review-workspace">
        Skip to workspace
      </a>
      <WorkspaceHeader {...theme} recorded />
      <main>
        <div className="case-bar">
          <nav aria-label="Examples">
            {cases.map((item) => (
              <a
                key={item.id}
                href={`?case=${item.id}`}
                aria-current={item === example ? "page" : undefined}
              >
                {item.title}
              </a>
            ))}
          </nav>
          <CopyButton label="Copy example link" read={() => link} />
          {report && (
            <ReviewPlan
              report={report}
              disabled={false}
              onProgress={setDecisions}
              onInspect={(id) => viewer.current?.inspect(id)}
            />
          )}
        </div>
        {unknown && <p role="status">Unknown example. Showing Checkout.</p>}
        {!report || !file ? (
          <section id="review-workspace" role="alert">
            <h1>Recording unavailable</h1>
            <p>
              This report could not be loaded or verified. Try another example
              or reload the page over HTTPS or localhost.
            </p>
          </section>
        ) : (
          <>
            <section className="guide" aria-label="Guided review">
              <div className="guide-question">
                <span className="eyebrow">{example.origin}</span>
                <h1>{example.question}</h1>
                <p>{example.explanation}</p>
              </div>
              <button
                className="guide-code"
                onClick={() => viewer.current?.openCode(example.change)}
              >
                <span>
                  <span className="visually-hidden">Inspect edit in </span>
                  <Icon name="code" />
                  {path}
                  <Icon name="arrow" />
                </span>
                {(["before", "after"] as const).map((side) => {
                  const lines = file[side]!.text.split(/\r?\n/);
                  const start = example[side][0];
                  const indent = lines[start - 1].search(/\S/);
                  return (
                    <span className={side} key={side}>
                      <b>{side === "before" ? "Before" : "After"}</b>
                      <code>
                        {example[side]
                          .map((line) => lines[line - 1].slice(indent))
                          .join("\n")}
                      </code>
                    </span>
                  );
                })}
              </button>
              <div className="guide-path">
                {pick ? (
                  <>
                    <div className="guide-meta">
                      <strong>
                        Rank {report.recommendations.indexOf(pick) + 1} ·
                        Unchanged test
                      </strong>
                      <span>
                        {pick.reason} · {reviewRevisions[pick.path_revision]}
                      </span>
                    </div>
                    <ol aria-label="Example dependency path">
                      {pick.evidence_path.map((id, index) => (
                        <li key={id}>
                          {index > 0 && <Icon name="arrow" />}
                          <button onClick={() => viewer.current?.inspect(id)}>
                            {id.split("::")[1]}
                          </button>
                        </li>
                      ))}
                    </ol>
                  </>
                ) : (
                  <>
                    <strong>
                      Discovered {coverage(report).discovered} · No supported
                      path
                    </strong>
                    <p>
                      Manual check in <code>test_standard_rate</code>
                    </p>
                    <code>getattr(import_module("rates"), "standard")</code>
                  </>
                )}
              </div>
              <div className="guide-actions">
                {pick && (
                  <button
                    className="primary"
                    onClick={() => viewer.current?.focusPath(pick.symbol)}
                  >
                    <Icon name="map" />
                    Map this path
                  </button>
                )}
                <button
                  className="secondary"
                  onClick={() => viewer.current?.openCode(example.change)}
                >
                  See full change
                  <Icon name="arrow" />
                </button>
              </div>
            </section>
            <div className="guide-note">
              <span>
                {example.note} <strong>Run the full suite.</strong>
              </span>
              {example.id === "feed" && (
                <a href="./NOTICE.txt" target="_blank" rel="noreferrer">
                  Revisions &amp; MIT notice <Icon name="external" />
                </a>
              )}
            </div>
            <ReviewWorkspace
              ref={viewer}
              report={report}
              decisions={decisions}
              theme={theme.theme}
              initialTest={example.test}
              initialChange={example.change}
            />
            <AnalysisDiagnostics report={report} />
            <footer>
              <span>{report.label}</span>
              <a download href={`./${example.id}.json`}>
                Export report · JSON includes source
              </a>
              <span>
                Recorded analysis · Review decisions stay in this browser. Live
                analysis is available in the local app.
              </span>
            </footer>
          </>
        )}
      </main>
    </div>
  );
}

const root = createRoot(document.getElementById("root")!);
root.render(<main role="status">Opening recorded analysis…</main>);
loadRecording(example)
  .catch(() => null)
  .then((report) => {
    root.render(
      <StrictMode>
        <Walkthrough report={report} />
      </StrictMode>,
    );
  });
