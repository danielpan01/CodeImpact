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
import { AnalysisDiagnostics } from "./AnalysisDiagnostics";
import { ReviewPlan } from "./ReviewPlan";
import { downloadFile, type ReviewDecisions } from "./review-plan";
import type { ReportOrigin } from "./ReportContext";
import { WorkspaceHeader } from "./WorkspaceHeader";
import { ReviewWorkspace, type ReviewNavigation } from "./ReviewWorkspace";
import { useTheme } from "./theme";

const ComparisonView = lazy(() => import("./ComparisonView"));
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
  const [error, setError] = useState("");
  const [errorKind, setErrorKind] = useState<AnalysisError["kind"]>("response");
  const [retrySnapshot, setRetrySnapshot] = useState<unknown>(undefined);
  const [snapshotError, setSnapshotError] = useState(false);
  const [syntaxError, setSyntaxError] = useState(false);
  const [busy, setBusy] = useState(false);
  const [inputOpen, setInputOpen] = useState(true);
  const [prUrl, setPrUrl] = useState("");
  const [retryPR, setRetryPR] = useState<string | null>(null);
  const viewer = useRef<ReviewNavigation>(null);
  const prInput = useRef<HTMLInputElement>(null);
  const snapshotButton = useRef<HTMLButtonElement>(null);
  const errorMessage = useRef<HTMLDivElement>(null);
  const newAnalysis = useRef<HTMLButtonElement>(null);
  const requestVersion = useRef(0);

  // Move focus after React commits the destination, never before it is mounted.
  const [focusRequest, setFocusRequest] = useState<{
    target: "input" | "snapshot" | "error";
  } | null>(null);
  useLayoutEffect(() => {
    switch (focusRequest?.target) {
      case "input":
        prInput.current?.focus();
        break;
      case "snapshot":
        snapshotButton.current?.focus();
        break;
      case "error":
        errorMessage.current?.focus();
        break;
    }
  }, [focusRequest]);
  function activateReport(next: Report, origin: ReportOrigin) {
    setDecisions(null);
    setReport(next);
    setOrigin(origin);
    setReportSession((session) => session + 1);
    setInputOpen(false);
    setRetrySnapshot(undefined);
    setFocusRequest(null);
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
                  onInspect={(id) => viewer.current?.inspect(id)}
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
            <ReviewWorkspace
              key={reportSession}
              ref={viewer}
              report={report}
              theme={theme}
              decisions={decisions}
              origin={origin}
            />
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
