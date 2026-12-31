import {
  useState,
  useRef,
  useEffect,
  useLayoutEffect,
  useImperativeHandle,
  type Ref,
} from "react";
import type { Viewport } from "@xyflow/react";
import type { Report } from "./types";
import type { Theme } from "./theme";
import type { ReviewDecisions } from "./review-plan";
import { Icon } from "./Icon";
import { defaultTestControls } from "./test-review";
import { ReportContext, type ReportOrigin } from "./ReportContext";
import { TestsView } from "./TestsView";
import { DependencyMap } from "./DependencyMap";
import { ChangesView } from "./ChangesView";
import { EvidenceInspector } from "./EvidenceInspector";

type View = "tests" | "graph" | "changes";
export interface ReviewNavigation {
  inspect(id: string): void;
  openCode(id: string): void;
  focusPath(id: string): void;
}

// Each activated report gets a new keyed workspace. The input and plan
// stay in the surrounding shell, independent of the current explorer view.
export function ReviewWorkspace({
  ref,
  report,
  theme,
  decisions,
  origin,
  initialTest,
  initialChange,
}: {
  ref: Ref<ReviewNavigation>;
  report: Report;
  theme: Theme;
  decisions: ReviewDecisions | null;
  origin?: ReportOrigin;
  initialTest?: string;
  initialChange?: string;
}) {
  const [selected, setSelected] = useState<string | null>(
    initialTest ?? report.recommendations[0]?.symbol ?? null,
  );
  const [selectedChange, setSelectedChange] = useState<string | null>(
    initialChange ??
      report.recommendations[0]?.evidence_path.at(-1) ??
      report.changed[0] ??
      null,
  );
  const [returnTest, setReturnTest] = useState<string | null>(null);
  const testPosition = useRef({ list: 0, page: 0 });
  const [showModules, setShowModules] = useState(false);
  const [query, setQuery] = useState("");
  const [testControls, setTestControls] = useState(defaultTestControls);
  const [focusedPath, setFocusedPath] = useState<string | null>(null);
  const mapViewport = useRef<Viewport | null>(null);
  const [view, setView] = useState<View>("tests");
  const [evidenceOpen, setEvidenceOpen] = useState(false);
  const explorer = useRef<HTMLElement>(null);
  const evidenceHeading = useRef<HTMLHeadingElement>(null);
  const evidenceTrigger = useRef<HTMLElement | null>(null);

  // Interactive analysis has an explicit load action. A recorded page starts
  // at its heading and leaves the first Tab stop at the skip link.
  // Each report session mounts a new workspace. Replaying its layout effect
  // must not take focus back from someone who has already moved on.
  const activated = useRef(false);
  useLayoutEffect(() => {
    if (origin && !activated.current) {
      activated.current = true;
      explorer.current?.focus({ preventScroll: true });
      window.scrollTo({ top: 0 });
    }
  }, [origin]);

  const [focusRequest, setFocusRequest] = useState<{
    target: "evidence" | "explorer" | "test" | "back";
    force?: boolean;
  } | null>(null);
  useLayoutEffect(() => {
    const compact = window.matchMedia("(max-width: 1100px)").matches;
    switch (focusRequest?.target) {
      case "evidence":
        if (compact || focusRequest.force) {
          evidenceHeading.current?.focus({ preventScroll: true });
        }
        if (compact || !origin) {
          document
            .getElementById("review-workspace")
            ?.scrollIntoView({ block: "start" });
        }
        break;
      case "explorer":
        explorer.current?.focus({ preventScroll: true });
        if (compact || !origin)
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
  }, [focusRequest, origin]);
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
        report.recommendations.some((r) => r.symbol === selected)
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

  function focusPath(id: string) {
    setSelected(id);
    setFocusedPath(id);
    mapViewport.current = null;
    changeView("graph");
    setFocusRequest({ target: "explorer" });
  }

  useImperativeHandle(ref, () => ({
    inspect(id) {
      changeView("tests");
      showEvidence(id, true);
    },
    openCode,
    focusPath,
  }));

  return (
    <>
      {origin && (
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
      )}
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
                id === "tests" && returnTest ? backToTest() : changeView(id)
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
          onClick={() => (evidenceOpen ? closeEvidence() : showEvidence())}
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
              <button className="secondary back-to-test" onClick={backToTest}>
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
          focusPath={focusPath}
          report={report}
          selected={selected}
          openCode={openCode}
          onBack={closeEvidence}
          headingRef={evidenceHeading}
        />
      </div>
    </>
  );
}
