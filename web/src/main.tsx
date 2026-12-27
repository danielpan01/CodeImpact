import {
  StrictMode,
  lazy,
  Suspense,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
} from "react";
import { createRoot } from "react-dom/client";
import "@xyflow/react/dist/style.css";
import "./style.css";
import "./review-tools.css";
import type { Report } from "./types";
import { AnalysisError, getReport } from "./api";
import { Icon } from "./Icon";
import { AnalysisInput } from "./AnalysisInput";
import { readSavedReport } from "./saved-report";
import { ReportContext, type ReportOrigin } from "./ReportContext";
import { TestsView } from "./TestsView";
import { DependencyMap } from "./DependencyMap";
import { ChangesView } from "./ChangesView";
import { EvidenceInspector } from "./EvidenceInspector";
import { AnalysisDiagnostics } from "./AnalysisDiagnostics";
import { ReviewPlan } from "./ReviewPlan";
import { downloadFile, type ReviewDecisions } from "./review-plan";
import { defaultTestControls } from "./test-review";
import type { Viewport } from "@xyflow/react";
import { useTheme } from "./theme";

const ComparisonView = lazy(() => import("./ComparisonView"));
function WorkspaceHeader({
  theme,
  toggleTheme,
  comparison = false,
  accessRequired = false,
}: ReturnType<typeof useTheme> & {
  comparison?: boolean;
  accessRequired?: boolean;
}) {
  return (
    <header className="topbar">
      <a className="brand" href="/" aria-label="CodeImpact home">
        <span className="brand-mark">
          <Icon name="impact" />
        </span>
        <span>
          Code<span className="brand-emphasis">Impact</span>
        </span>
      </a>
      <span className="nav-context">
        {comparison ? "Offline comparison" : "Developer workspace"}
      </span>
      <div className="top-actions">
        <span className="local-status">
          <i />{" "}
          {comparison
            ? "Read-only"
            : accessRequired
              ? "Pilot service"
              : "Local analysis"}
        </span>
        <button
          className="theme-toggle"
          aria-label={`Switch to ${theme === "light" ? "dark" : "light"} theme`}
          title="Switch light or dark appearance"
          onClick={toggleTheme}
        >
          <Icon name={theme === "light" ? "moon" : "sun"} />
          <span>{theme === "light" ? "Dark" : "Light"}</span>
        </button>
        {comparison ? (
          <a href="/">
            {" "}
            <Icon name="back" /> Dashboard
          </a>
        ) : (
          <a
            href="/docs"
            target="_blank"
            rel="noreferrer"
            aria-label="API reference"
          >
            <span className="top-link-label">API reference</span>{" "}
            <Icon name="external" />
          </a>
        )}
      </div>
    </header>
  );
}

function OfflineComparison() {
  const theme = useTheme();
  return (
    <div className="app-shell">
      <WorkspaceHeader {...theme} comparison />
      <Suspense
        fallback={
          <main>
            <p role="status">Loading comparison…</p>
          </main>
        }
      >
        <ComparisonView />
      </Suspense>
    </div>
  );
}

type View = "tests" | "graph" | "changes";
function App() {
  const { theme, toggleTheme } = useTheme();
  const [report, setReport] = useState<Report | null>(null);
  const [accessKey, setAccessKey] = useState("");
  const [accessRequired, setAccessRequired] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/config", { signal: controller.signal })
      .then((response) => (response.ok ? response.json() : null))
      .then((config) => {
        if (config?.access_required) setAccessRequired(true);
      })
      .catch(() => {}); // A failed config request must not prevent the public demo.
    return () => controller.abort();
  }, []);
  const [origin, setOrigin] = useState<ReportOrigin>({ kind: "demo" });
  const [decisions, setDecisions] = useState<ReviewDecisions | null>(null);
  const [reportSession, setReportSession] = useState(0);
  const [fileError, setFileError] = useState("");
  const [openingFile, setOpeningFile] = useState(false);
  const [selected, setSelected] = useState<string | null>(null);
  const [selectedChange, setSelectedChange] = useState<string | null>(null);
  const [returnTest, setReturnTest] = useState<string | null>(null);
  const testPosition = useRef({ list: 0, page: 0 });
  const [showModules, setShowModules] = useState(false);
  const [query, setQuery] = useState("");
  const [testControls, setTestControls] = useState(defaultTestControls);
  const [focusedPath, setFocusedPath] = useState<string | null>(null);
  const mapViewport = useRef<Viewport | null>(null);
  const [error, setError] = useState("");
  const [errorKind, setErrorKind] = useState<AnalysisError["kind"]>("response");
  const [retrySnapshot, setRetrySnapshot] = useState<unknown>(undefined);
  const [snapshotError, setSnapshotError] = useState(false);
  const [syntaxError, setSyntaxError] = useState(false);
  const [busy, setBusy] = useState(false);
  const [view, setView] = useState<View>("tests");
  const [inputOpen, setInputOpen] = useState(true);
  const [evidenceOpen, setEvidenceOpen] = useState(false);
  const [prUrl, setPrUrl] = useState("");
  const [retryPR, setRetryPR] = useState<string | null>(null);
  const explorer = useRef<HTMLElement>(null);
  const evidenceHeading = useRef<HTMLHeadingElement>(null);
  const prInput = useRef<HTMLInputElement>(null);
  const snapshotButton = useRef<HTMLButtonElement>(null);
  const errorMessage = useRef<HTMLDivElement>(null);
  const newAnalysis = useRef<HTMLButtonElement>(null);
  const evidenceTrigger = useRef<HTMLElement | null>(null);
  const requestVersion = useRef(0);

  // Move focus after React commits the destination, never before it is mounted.
  const [focusRequest, setFocusRequest] = useState<{
    target:
      | "loaded"
      | "input"
      | "snapshot"
      | "evidence"
      | "explorer"
      | "test"
      | "back"
      | "error";
    force?: boolean;
  } | null>(null);
  useLayoutEffect(() => {
    const compact = window.matchMedia("(max-width: 1100px)").matches;
    switch (focusRequest?.target) {
      case "loaded":
        explorer.current?.focus({ preventScroll: true });
        window.scrollTo({ top: 0 });
        break;
      case "input":
        prInput.current?.focus();
        break;
      case "snapshot":
        snapshotButton.current?.focus();
        break;
      case "error":
        errorMessage.current?.focus();
        break;
      case "evidence":
        if (compact || focusRequest.force) {
          evidenceHeading.current?.focus({ preventScroll: true });
        }
        if (compact) {
          document
            .getElementById("review-workspace")
            ?.scrollIntoView({ block: "start" });
        }
        break;
      case "explorer":
        explorer.current?.focus({ preventScroll: true });
        if (compact)
          document
            .getElementById("review-workspace")
            ?.scrollIntoView({ block: "start" });
        break;
      case "back": {
        const trigger = evidenceTrigger.current;
        if (trigger?.isConnected && trigger.getClientRects().length)
          trigger.focus();
        else explorer.current?.focus();
        break;
      }
      case "test": {
        const panel = explorer.current;
        if (!panel) break;
        const list = panel.querySelector(".test-list");
        if (list) list.scrollTop = testPosition.current.list;
        window.scrollTo({ top: testPosition.current.page });
        const row =
          panel.querySelector<HTMLButtonElement>(".test-row.selected");
        (row ?? panel).focus({ preventScroll: true });
        break;
      }
    }
  }, [focusRequest]);
  useEffect(() => {
    const media = window.matchMedia("(max-width: 1100px)");
    let inspectorHadFocus = false;
    const trackFocus = (event: FocusEvent) => {
      // Some engines blur a focused element as soon as its pane becomes hidden,
      // before the media-query event arrives. Retain the last real focus target.
      if (event.target !== document.body)
        inspectorHadFocus = !!evidenceHeading.current
          ?.closest("aside")
          ?.contains(event.target as Node);
    };
    const retainFocus = () => {
      const inspector = evidenceHeading.current?.closest("aside");
      if (
        media.matches &&
        inspectorHadFocus &&
        inspector &&
        !inspector.getClientRects().length
      ) {
        setEvidenceOpen(true);
        setFocusRequest({ target: "evidence" });
      }
    };
    document.addEventListener("focusin", trackFocus);
    media.addEventListener("change", retainFocus);
    // WebKit can coalesce rapid breakpoint changes into one resize without a
    // media-query change event. Recover only when the focused pane became hidden.
    window.addEventListener("resize", retainFocus);
    return () => {
      document.removeEventListener("focusin", trackFocus);
      media.removeEventListener("change", retainFocus);
      window.removeEventListener("resize", retainFocus);
    };
  }, []);

  function activateReport(next: Report, origin: ReportOrigin) {
    setDecisions(null);
    setReport(next);
    setOrigin(origin);
    setReportSession((session) => session + 1);
    setEvidenceOpen(false);
    setReturnTest(null);
    testPosition.current = { list: 0, page: 0 };
    setSelected(next.recommendations[0]?.symbol ?? null);
    setSelectedChange(
      next.recommendations[0]?.evidence_path.at(-1) ?? next.changed[0] ?? null,
    );
    setQuery("");
    setShowModules(false);
    setTestControls(defaultTestControls);
    setFocusedPath(null);
    mapViewport.current = null;
    setView("tests");
    setInputOpen(false);
    setRetrySnapshot(undefined);
    setFocusRequest({ target: "loaded" });
  }

  async function openSaved(file: File) {
    const version = ++requestVersion.current;
    setBusy(true);
    setOpeningFile(true);
    setFileError("");
    setError("");
    try {
      const next = await readSavedReport(file);
      if (version === requestVersion.current)
        activateReport(next, { kind: "file", name: file.name });
    } catch (error) {
      if (version === requestVersion.current)
        setFileError(
          error instanceof Error
            ? error.message
            : "The saved report could not be opened.",
        );
    } finally {
      if (version === requestVersion.current) {
        setOpeningFile(false);
        setBusy(false);
      }
    }
  }

  async function load(body?: unknown, githubUrl?: string) {
    const version = ++requestVersion.current;
    setBusy(true);
    setError("");
    setFileError("");
    setErrorKind("response");
    setSnapshotError(body !== undefined);
    setSyntaxError(false);
    setRetrySnapshot(body);
    // Keep the current report, selection and any in-memory plan until the
    // replacement succeeds. Activation is the sole reset point.
    setInputOpen(true);
    setRetryPR(githubUrl ?? null);
    try {
      const next = await getReport(
        githubUrl
          ? "/api/github/pr"
          : body !== undefined
            ? "/api/analyze"
            : "/api/demo",
        githubUrl ? { url: githubUrl } : body,
        accessKey,
      );
      if (version !== requestVersion.current) return;
      activateReport(next, {
        kind: githubUrl ? "github" : body !== undefined ? "snapshots" : "demo",
      });
    } catch (e) {
      if (version !== requestVersion.current) return;
      setError(e instanceof Error ? e.message : "Could not load analysis");
      setErrorKind(e instanceof AnalysisError ? e.kind : "response");
      if (e instanceof AnalysisError && e.kind === "access")
        setAccessRequired(true);
      setFocusRequest({ target: "error" });
    } finally {
      if (version === requestVersion.current) setBusy(false);
    }
  }
  async function upload(file: File) {
    // Bound the upload before reading it. Python source stays JSON string data.
    const version = ++requestVersion.current;
    setBusy(true);
    setError("");
    setFileError("");
    setInputOpen(true);
    setRetrySnapshot(undefined);
    setSnapshotError(true);
    setSyntaxError(false);
    try {
      if (file.size > 6_000_000) throw new Error("Snapshot file exceeds 6 MB.");
      let body: unknown;
      try {
        body = JSON.parse(
          new TextDecoder("utf-8", { fatal: true }).decode(
            await file.arrayBuffer(),
          ),
        );
      } catch (error) {
        if (error instanceof SyntaxError) {
          if (version === requestVersion.current) setSyntaxError(true);
          throw new Error(
            "This file is not valid JSON. Choose a pair with base.files and head.files objects, or use Retry demo for a working example.",
          );
        }
        throw new Error(
          "This file is not valid JSON. Use UTF-8 encoding. Choose a snapshot pair with base.files and head.files objects.",
        );
      }
      if (version === requestVersion.current) await load(body);
    } catch (e) {
      if (version !== requestVersion.current) return;
      // Reading failed locally, so the existing report and review are still valid.
      setRetryPR(null);
      setError(e instanceof Error ? e.message : "Invalid JSON");
      setErrorKind("input");
      setFocusRequest({ target: "error" });
    } finally {
      if (version === requestVersion.current) setBusy(false);
    }
  }
  function rememberPosition() {
    const list = explorer.current?.querySelector(".test-list");
    // In compact layouts the inspector hides the list and reflows the page.
    // Keep the last position from before the user opened the inspector.
    if (list?.getClientRects().length) {
      testPosition.current = { list: list.scrollTop, page: window.scrollY };
    }
  }
  function showEvidence(id?: string, force = false, trigger?: HTMLElement) {
    rememberPosition();
    evidenceTrigger.current =
      trigger ?? (document.activeElement as HTMLElement);
    if (id) setSelected(id);
    setEvidenceOpen(true);
    setFocusRequest({ target: "evidence", force });
  }
  function closeEvidence() {
    setEvidenceOpen(false);
    setFocusRequest({
      target: evidenceTrigger.current?.classList.contains("test-row")
        ? "test"
        : "back",
    });
  }

  function changeView(next: View) {
    if (next === "changes" && view === "tests") {
      rememberPosition();
      setReturnTest(
        report?.recommendations.some((r) => r.symbol === selected)
          ? selected
          : null,
      );
    } else if (next !== "changes") {
      setReturnTest(null);
    }
    setView(next);
    setEvidenceOpen(false);
  }
  function backToTest() {
    setSelected(returnTest);
    changeView("tests");
    setFocusRequest({ target: "test" });
  }
  function openCode(id: string | null) {
    setSelectedChange(id);
    changeView("changes");
    setFocusRequest({ target: "explorer" });
  }

  function download() {
    if (!report) return;
    downloadFile(
      "codeimpact-report.json",
      JSON.stringify(report, null, 2),
      "application/json",
    );
  }
  function closeInput() {
    setInputOpen(false);
    setFileError("");
    setError("");
    setRetrySnapshot(undefined);
    setRetryPR(null);
    newAnalysis.current?.focus();
  }
  return (
    <div className="app-shell">
      <a className="skip-link" href="#review-workspace">
        Skip to workspace
      </a>
      <WorkspaceHeader
        theme={theme}
        toggleTheme={toggleTheme}
        accessRequired={accessRequired}
      />
      <main>
        {(report || busy || error) && (
          <div className="workspace-bar">
            <span>
              Workspace <span className="separator">/</span>{" "}
              <strong>Change analysis</strong>
            </span>
            <div className="actions">
              <button
                className="secondary"
                ref={newAnalysis}
                disabled={busy || !report}
                aria-expanded={inputOpen}
                aria-controls="analysis-entry"
                onClick={() => {
                  setInputOpen(true);
                  setFocusRequest({ target: "input" });
                }}
              >
                <Icon name="plus" /> New analysis
              </button>
              {report && (
                <ReviewPlan
                  disabled={busy}
                  onProgress={setDecisions}
                  key={reportSession}
                  report={report}
                  onInspect={(id) => {
                    changeView("tests");
                    showEvidence(id, true);
                  }}
                />
              )}
              <div className="export-action">
                <button
                  className="secondary"
                  onClick={download}
                  disabled={!report || busy || !!error}
                  aria-describedby="export-notice"
                >
                  <Icon name="download" /> Export report
                </button>
                <small id="export-notice">Export includes source code</small>
              </div>
            </div>
          </div>
        )}
        {busy && !openingFile && (
          <div
            role="status"
            aria-live="polite"
            aria-atomic="true"
            className="analysis-status"
          >
            <Icon name="clock" />
            <div>
              <strong>
                {retryPR ? "Reading GitHub revisions…" : "Loading analysis…"}
              </strong>
              <p>
                {retryPR
                  ? "Fetching complete Python snapshots and analyzing dependencies…"
                  : "Comparing the before and after snapshots and tracing dependencies."}
              </p>
            </div>
          </div>
        )}
        {error && (
          <div className="error" role="alert" tabIndex={-1} ref={errorMessage}>
            <Icon name="alert" />
            <div>
              <strong>
                {
                  {
                    network: "Connection unavailable",
                    limited: "Request temporarily limited",
                    access: "Pilot access required",
                    input: "Check your analysis input",
                    response: "Analysis could not complete",
                  }[errorKind]
                }
              </strong>
              <p>{error}</p>
              {report && (
                <p>
                  Your previous report is still open. Close the analysis input
                  to resume exporting it.
                </p>
              )}
            </div>
            <div className="recovery-actions">
              <button
                className="secondary"
                onClick={() => {
                  setInputOpen(true);
                  setFocusRequest({
                    target: snapshotError ? "snapshot" : "input",
                  });
                }}
              >
                {snapshotError ? "Choose a snapshot" : "Edit PR URL"}
              </button>
              {(!snapshotError ||
                syntaxError ||
                retrySnapshot !== undefined) && (
                <button
                  className="secondary"
                  disabled={busy}
                  onClick={() => void load(retrySnapshot, retryPR ?? undefined)}
                >
                  {retryPR
                    ? "Retry GitHub PR"
                    : retrySnapshot !== undefined
                      ? "Retry snapshots"
                      : "Retry demo"}
                </button>
              )}
            </div>
          </div>
        )}
        <div
          id="analysis-entry"
          hidden={!inputOpen}
          aria-busy={busy}
          onKeyDown={(event) => {
            if (event.key === "Escape" && report && !busy) closeInput();
          }}
        >
          <AnalysisInput
            busy={busy}
            prUrl={prUrl}
            setPrUrl={setPrUrl}
            onPR={() => void load(undefined, prUrl.trim())}
            onDemo={() => void load()}
            onUpload={(file) => void upload(file)}
            onOpenSaved={(file) => void openSaved(file)}
            fileError={fileError}
            openingFile={openingFile}
            inputRef={prInput}
            snapshotButtonRef={snapshotButton}
            invalidPR={!!error && !snapshotError && errorKind === "input"}
            accessRequired={accessRequired}
            accessKey={accessKey}
            setAccessKey={setAccessKey}
            onClose={report ? closeInput : undefined}
          />
        </div>
        {report ? (
          <div hidden={busy && !openingFile}>
            <ReportContext
              report={report}
              origin={origin}
              decisions={decisions}
              onFilter={(category) => {
                setTestControls({ ...testControls, category });
                changeView("tests");
                setFocusRequest({ target: "explorer" });
              }}
            />
            <div className="workspace-nav" id="review-workspace">
              <nav className="view-toggle" aria-label="Explorer view">
                {(
                  [
                    ["tests", "Tests", "tests"],
                    ["graph", "Map", "map"],
                    ["changes", "Changes", "code"],
                  ] as const
                ).map(([id, label, icon]) => (
                  <button
                    key={id}
                    aria-pressed={view === id}
                    onClick={() =>
                      id === "tests" && returnTest
                        ? backToTest()
                        : changeView(id)
                    }
                  >
                    <Icon name={icon} />
                    {label}
                    {id !== "graph" && (
                      <span className="view-count">
                        {id === "tests"
                          ? report.recommendations.length
                          : report.changes.length}
                      </span>
                    )}
                  </button>
                ))}
              </nav>
              <button
                className="secondary evidence-toggle"
                aria-expanded={evidenceOpen}
                onClick={() =>
                  evidenceOpen ? closeEvidence() : showEvidence()
                }
              >
                <Icon name="evidence" />{" "}
                {evidenceOpen ? "Close evidence" : "View evidence"}
              </button>
              <span className="workspace-hint">
                Review the change. Follow the evidence.
              </span>
            </div>
            <div
              className={`explorer-layout ${evidenceOpen ? "evidence-open" : ""}`}
              onKeyDown={(event) => {
                if (event.key === "Escape" && evidenceOpen) {
                  event.stopPropagation();
                  closeEvidence();
                }
              }}
            >
              <section
                key={reportSession}
                className="graph-panel"
                ref={explorer}
                tabIndex={-1}
                aria-label="Change explorer"
              >
                <div className="panel-heading">
                  <div>
                    <h2>
                      {view === "tests"
                        ? "Recommended tests"
                        : view === "graph"
                          ? "Dependency map"
                          : "Changed code"}
                    </h2>
                    <p id="review-scope">
                      {view === "tests"
                        ? report.recommendations.length > 1
                          ? "For review only. Filters use these ranks. Run the full suite."
                          : "Prioritized by static evidence. Scores are heuristics, not failure probabilities."
                        : view === "graph"
                          ? "Select a symbol to inspect its dependencies and revision evidence."
                          : "Before and after · exact analyzed source"}
                    </p>
                  </div>
                  {view === "tests" && report.recommendations.length > 0 && (
                    <button
                      className="secondary trace-toggle"
                      title="Show test paths and review assumptions"
                      aria-pressed={!!testControls.trails}
                      onClick={() =>
                        setTestControls({
                          ...testControls,
                          trails: !testControls.trails,
                        })
                      }
                    >
                      <Icon name="evidence" />
                      Trace view
                    </button>
                  )}
                  {view === "changes" && returnTest && (
                    <button
                      className="secondary back-to-test"
                      onClick={backToTest}
                    >
                      <Icon name="back" /> Back to test
                    </button>
                  )}
                </div>
                {view === "tests" ? (
                  <TestsView
                    decisions={decisions}
                    controls={testControls}
                    setControls={setTestControls}
                    report={report}
                    selected={selected}
                    onSelect={(id, trigger) => showEvidence(id, false, trigger)}
                    onChanges={() =>
                      openCode(selectedChange ?? report.changed[0] ?? null)
                    }
                  />
                ) : view === "graph" ? (
                  <DependencyMap
                    theme={theme}
                    focusedPath={focusedPath}
                    setFocusedPath={setFocusedPath}
                    viewport={mapViewport}
                    report={report}
                    selected={selected}
                    onSelect={showEvidence}
                    query={query}
                    setQuery={setQuery}
                    showModules={showModules}
                    setShowModules={setShowModules}
                  />
                ) : (
                  <ChangesView
                    report={report}
                    selected={selectedChange}
                    onSelect={(id) => {
                      setSelectedChange(id);
                      setSelected(id);
                    }}
                  />
                )}
              </section>
              <EvidenceInspector
                trace={!!testControls.trails}
                key={"inspector-" + reportSession}
                focusPath={(id) => {
                  setFocusedPath(id);
                  mapViewport.current = null;
                  changeView("graph");
                  setFocusRequest({ target: "explorer" });
                }}
                report={report}
                selected={selected}
                openCode={openCode}
                onBack={closeEvidence}
                headingRef={evidenceHeading}
              />
            </div>
          </div>
        ) : (
          <div id="review-workspace" />
        )}
        {report && <AnalysisDiagnostics key={reportSession} report={report} />}
        <footer>
          <span>
            CodeImpact <span className="separator">/</span> Explainable
            change-impact analysis
          </span>
          <a
            href="/?compare"
            className="comparison-link"
            target="_blank"
            rel="noreferrer"
          >
            Compare experiments <Icon name="external" />
          </a>
          <span>Python · source as data</span>
        </footer>
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <StrictMode>
    {new URLSearchParams(location.search).has("compare") ? (
      <OfflineComparison />
    ) : (
      <App />
    )}
  </StrictMode>,
);
