import { MeridianSafety } from "./MeridianSafety";
import meridianLicenses from "./meridian-licenses.json" with { type: "json" };
import {
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type KeyboardEvent,
} from "react";
import { Icon } from "./Icon";
import { isIllustration } from "./lifecycle-comparison";
import { LifecycleEvidence } from "./LifecycleEvidence";
import { AtlasInvestigation } from "./AtlasInvestigation";
import { CollisionReview } from "./CollisionReview";
import horizonLicenses from "./horizon-licenses.json" with { type: "json" };
import prismLicenses from "./prism-licenses.json" with { type: "json" };
import { ComparisonProof } from "./ComparisonProof";
import {
  readComparison,
  sides,
  totals,
  type Budget,
  type Comparison,
  type Side,
} from "./comparison";
import {
  filters,
  reviewRows,
  type selection,
  type Filter,
} from "./comparison-selection";
import { reviewLimits } from "./test-review";
import "./comparison.css";

const licenses = { ...horizonLicenses, ...prismLicenses, ...meridianLicenses };
const pageSize = 25;
const horizonExamples = {
  inject: {
    title: "Trace callable",
    repository: "xlevus/python-diana",
    hint: "Follow an injected function through its wrapper to the edited loop.",
    load: () => import("./horizon-inject.json"),
  },
  keys: {
    title: "Check withdrawals",
    repository: "rafa-acioly/animal_case",
    hint: "Compare an early rejection with an argument bound to a different path.",
    load: () => import("./horizon-keys.json"),
  },
  freezer: {
    title: "Inspect plugin",
    repository: "pytest-dev/pytest-freezer",
    hint: "Identify the installation assumption that enables fixture delivery.",
    load: () => import("./horizon-freezer.json"),
  },
  preprocess: {
    title: "Investigate misses",
    repository: "CakeCrusher/mimicbot",
    hint: "Inspect two unranked CLI clues when neither engine selects a test.",
    load: () => import("./horizon-preprocess.json"),
  },
};
const meridianExamples = {
  recover: {
    title: "Trace socket call",
    repository: "dgzlopes/tcp-latency",
    hint: "See why four calls depend on local socket setup, then inspect what stops the negative range.",
    load: () => import("./meridian-recover.json"),
  },
  guard: {
    title: "Check default argument",
    repository: "amhsirak/jsonwiz",
    hint: "Follow the default value through every call. Compare the bypass with the original resolved path.",
    load: () => import("./meridian-guard.json"),
  },
};
const studies = { ...horizonExamples, ...meridianExamples };
const shortcuts = [
  ["recovered", "Recovered"],
  ["missed", "Missed"],
  ["removed", "Removed"],
  ["displaced", "Displaced"],
  ["uncertain", "Uncertain"],
  ["conditional", "Conditional"],
] as const;

function Metrics({
  side,
  view,
  budget,
}: {
  side: Side;
  view: Comparison;
  budget: Budget;
}) {
  const { counts } = useMemo(
    () => totals(view.rows, side, budget),
    [view, side, budget],
  );
  const { picked, affected, missed, unaffected } = counts;
  const ratio = (den: number) =>
    den ? affected + "/" + den : <span aria-label="Undefined">—</span>;
  return (
    <section
      className={"comparison-stats " + side}
      data-large={view.rows.length >= 100}
    >
      <h3>
        <span>{side === "candidate" ? "Candidate" : "Reference"}</span>{" "}
        <code>{view[side]}</code>
      </h3>
      <dl>
        <div>
          <dt>Picked</dt>
          <dd>{picked}</dd>
        </div>
        <div>
          <dt>Affected</dt>
          <dd>{affected}</dd>
        </div>
        <div>
          <dt>Missed</dt>
          <dd>{missed}</dd>
        </div>
        <div>
          <dt>Precision</dt>
          <dd>{ratio(affected + unaffected)}</dd>
        </div>
        <div>
          <dt>Recall</dt>
          <dd>{ratio(affected + missed)}</dd>
        </div>
      </dl>
    </section>
  );
}

function FileInfo({ view, budget }: { view: Comparison; budget: Budget }) {
  const data = view.experiment;
  return (
    <details className="comparison-file">
      <summary>How to read these results</summary>
      <div>
        <p>
          The candidate’s picks come first, then tests only the reference
          picked, then the remaining tests by ID. Use Show tests to separate
          changes in the recorded path from changes in the decision or its
          supporting facts.
        </p>
        <p>
          Precision counts affected picks among classified picks. Recall counts
          affected picks among all affected tests in this pool. A dash means the
          ratio is undefined. Source judgments cannot predict test failures.
        </p>
        <p>
          Ranks always refer to the full order for the pool. Removed tests no
          longer have a candidate rank. Displaced tests still have one below the
          cutoff. Recovered tests are affected picks missed by the reference at
          this budget.
        </p>
        <p>
          {sides.map((side) => {
            const c = totals(view.rows, side, budget).counts;
            return (
              <span key={side}>
                <b>{side === "candidate" ? "Candidate" : "Reference"}</b> ·{" "}
                {c.unaffected} unaffected · {c.uncertain} uncertain ·{" "}
                {c.unclassified} unclassified · {c.unused} unused slots
                <br />
              </span>
            );
          })}
        </p>
        {data?.atlas && (
          <p>
            {data.meridian
              ? "Meridian"
              : data.prism
                ? "Prism"
                : data.horizon
                  ? "Horizon"
                  : "Atlas"}{" "}
            compares frozen experimental judgments. The local checksum and
            bundled study digest identify the recorded projection. They cannot
            verify upstream source or runtime behavior. A timeline shows
            supported static steps in one revision. Steps in a conditional
            timeline depend on the listed scenario. Unresolved prerequisites
            leave the evidence incomplete.
          </p>
        )}
        {data && (
          <dl>
            <dt>Population</dt>
            <dd>{data.population}</dd>
            {sides.map((s) => (
              <div key={s}>
                <dt>
                  {s === "reference" ? "Reference" : "Candidate"} evidence
                </dt>
                <dd>{data.origins[s] ?? "No archived witnesses"}</dd>
              </div>
            ))}
            <dt>Input pair</dt>
            <dd>
              <code>{data.inputs_sha256}</code>
            </dd>
            <dt>Base snapshot</dt>
            <dd>
              <code>{data.base}</code>
            </dd>
            <dt>Head snapshot</dt>
            <dd>
              <code>{data.head}</code>
            </dd>
            {(data.horizon || data.prism || data.meridian) &&
              Object.hasOwn(licenses, view.case) && (
                <div>
                  <dt>Source attribution</dt>
                  <dd>
                    <pre className="horizon-license">
                      {licenses[view.case as keyof typeof licenses]}
                    </pre>
                  </dd>
                </div>
              )}
          </dl>
        )}
        <p>
          <code>
            {data?.meridian
              ? "meridian-comparison-v1"
              : data?.prism
                ? "prism-comparison-v1"
                : data?.horizon
                  ? "horizon-comparison-v1"
                  : data?.atlas
                    ? "atlas-comparison-v1"
                    : data?.lifecycle
                      ? "lifecycle-comparison-v1"
                      : data
                        ? "semantic-comparison-v1"
                        : "impact-comparison-v1"}
          </code>{" "}
          · Local file. Use the offline evaluation to verify its source and
          history.
        </p>
      </div>
    </details>
  );
}

function TestRow({
  item,
  view,
  budget,
  open,
  select,
}: {
  item: ReturnType<typeof selection>;
  view: Comparison;
  budget: Budget;
  open: boolean;
  select: (id: string | null) => void;
}) {
  const summary = useRef<HTMLElement>(null);
  const { row, matches, label, status } = item;
  const [file, name] = row.test.split("::");
  function close() {
    select(null);
    summary.current?.focus({ preventScroll: true });
    summary.current?.scrollIntoView({ block: "nearest" });
  }
  function navigate(e: KeyboardEvent<HTMLElement>) {
    const keys = ["ArrowDown", "ArrowUp", "Home", "End"];
    if (!keys.includes(e.key) || e.altKey || e.ctrlKey || e.metaKey) return;
    const entries = Array.from(
      e.currentTarget
        .closest(".comparison-list")!
        .querySelectorAll<HTMLElement>(".comparison-row > summary"),
    );
    const index = entries.indexOf(e.currentTarget);
    e.preventDefault();
    entries[
      e.key === "Home"
        ? 0
        : e.key === "End"
          ? entries.length - 1
          : index + (e.key === "ArrowUp" ? -1 : 1)
    ]?.focus();
  }
  useLayoutEffect(() => {
    if (open) summary.current?.scrollIntoView({ block: "nearest" });
  }, [open]);
  return (
    <details
      className="comparison-row"
      open={open}
      onKeyDown={(e) => {
        if (open && e.key === "Escape") {
          e.stopPropagation();
          close();
        }
      }}
    >
      <summary
        ref={summary}
        onKeyDown={navigate}
        onClick={(e) => {
          e.preventDefault();
          if (open) close();
          else select(row.test);
        }}
      >
        <Icon name="chevron" />
        <span className="comparison-test">
          <code>{name}</code>
          <span>{file}</span>
        </span>
        <span className="comparison-labels">
          <b className={matches.removed ? "removed" : status}>{label}</b>
          <span>
            {row.label}
            {matches.missed && " · missed by candidate"}
          </span>
        </span>
        <span className="comparison-rank">
          <span>
            <span className="visually-hidden">Reference rank </span>
            {row.reference.rank ?? "—"}
          </span>
          <Icon name="arrow" />
          <span>
            <span className="visually-hidden">Candidate rank </span>
            {row.candidate.rank ?? "—"}
          </span>
        </span>
      </summary>
      {open && (
        <>
          {view.experiment?.lifecycle && (
            <div className="comparison-delta">
              <b>
                {isIllustration(view)
                  ? "Authored example"
                  : "Draft source review"}
              </b>
              {matches.evidence && <span>Path changed</span>}
              {matches.decision && <span>Explanation changed</span>}
              {matches.conditional && <span>Framework assumption</span>}
              {matches.blocked && <span>Unresolved step</span>}
            </div>
          )}
          <div className="comparison-sides">
            {sides.map((side) => (
              <ComparisonProof
                key={side}
                side={side}
                engine={view[side]}
                detail={row[side]}
                budget={budget}
              />
            ))}
          </div>
          {sides.map(
            (side) =>
              row[side].lifecycle && (
                <LifecycleEvidence
                  key={side}
                  side={side}
                  trace={row[side].lifecycle!}
                  removed={!!row[side].withheld}
                />
              ),
          )}
          <div className="comparison-return">
            <button className="text-button" onClick={close}>
              <Icon name="back" /> Back to test
            </button>
          </div>
        </>
      )}
    </details>
  );
}

function Results({ view }: { view: Comparison }) {
  const [filter, setFilter] = useState<Filter>("all");
  const [query, setQuery] = useState("");
  const [budget, setBudget] = useState(view.budget);
  const [offset, setOffset] = useState(0);
  const [active, setActive] = useState<string | null>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const search = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => {
    heading.current?.focus({ preventScroll: true });
    window.scrollTo(0, 0);
  }, []);
  const all = useMemo(() => reviewRows(view.rows, budget), [view, budget]);
  const counts = useMemo(
    () =>
      shortcuts
        .filter(([key]) => view.experiment?.lifecycle || key !== "conditional")
        .map(([key, label]) => ({
          key,
          label,
          total: all.filter((item) => item.matches[key]).length,
        })),
    [all, view],
  );
  const term = query.toLowerCase().trim();
  const rows = useMemo(
    () =>
      all.filter(
        (item) =>
          item.matches[filter] && item.row.test.toLowerCase().includes(term),
      ),
    [all, filter, term],
  );
  const last = Math.min(offset + pageSize, rows.length);
  function resetPage() {
    setOffset(0);
    setActive(null);
  }
  function move(next: number) {
    setActive(null);
    setOffset(next);
    list.current?.focus();
    list.current?.scrollIntoView({ block: "start" });
  }
  function clear() {
    setFilter("all");
    setQuery("");
    resetPage();
    search.current?.focus();
  }
  return (
    <>
      <div className="comparison-caption">
        <div>
          <h2 ref={heading} tabIndex={-1}>
            {view.case}
          </h2>
          <p>
            {view.repository} ·{" "}
            {view.pool === "unchanged" ? "Unchanged tests" : "Whole head"} ·{" "}
            {view.rows.length.toLocaleString("en-US")}{" "}
            {view.rows.length === 1 ? "test" : "tests"}
          </p>
        </div>
        <div
          className="comparison-budget"
          role="group"
          aria-label="Test budget"
        >
          <span>Budget</span>
          <div>
            {[...reviewLimits, "all" as const].map((k) => (
              <button
                key={k}
                aria-label={k === "all" ? "All ranks" : "Top " + k}
                aria-pressed={budget === k}
                onClick={() => {
                  setBudget(k);
                  resetPage();
                }}
              >
                {k === "all" ? "All" : k}
              </button>
            ))}
          </div>
        </div>
      </div>
      <div className="comparison-overview">
        <div className="comparison-sides">
          {sides.map((side) => (
            <Metrics key={side} side={side} view={view} budget={budget} />
          ))}
        </div>
        <div
          className="comparison-shortcuts"
          role="group"
          aria-label="Filter selection changes"
        >
          {counts.map(({ key, label, total }) => (
            <button
              key={key}
              aria-pressed={filter === key}
              onClick={() => {
                setFilter(filter === key ? "all" : key);
                resetPage();
              }}
            >
              {label} <b>{total}</b>
            </button>
          ))}
        </div>
      </div>
      <div className="comparison-note">
        <p>
          {isIllustration(view) ? (
            <>
              <b>Authored example</b> Illustrative labels and ranks. No measured
              results.
            </>
          ) : (
            <>
              <b>Draft labels</b> Based on source review. Counts follow the
              selected budget.
            </>
          )}
        </p>
        <FileInfo view={view} budget={budget} />
      </div>
      {view.experiment &&
        sides.some((s) => view.experiment!.origins[s] === null) && (
          <p className="comparison-limitation">
            <Icon name="info" /> Historical witness unavailable for{" "}
            {sides
              .filter((s) => view.experiment!.origins[s] === null)
              .map((s) => view[s])
              .join(" and ")}
            . Only recorded ranks and selections are shown for that engine.
          </p>
        )}
      {view.experiment?.lifecycle && (
        <div className="comparison-summary">
          <span>
            {all.filter((x) => x.matches.unnecessary).length} unaffected removed
            from the full order
          </span>
          <span>
            {all.filter((x) => x.matches.excess).length} new unaffected picks at
            this budget
          </span>
        </div>
      )}
      <section className="comparison-list">
        <div className="test-toolbar">
          <label className="test-search">
            <span>Search tests</span>
            <input
              ref={search}
              type="search"
              placeholder="Test or file name…"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                resetPage();
              }}
            />
            <Icon name="search" />
          </label>
          <label>
            <span>Show tests</span>
            <select
              value={filter}
              data-active={filter !== "all"}
              onChange={(e) => {
                setFilter(e.target.value as Filter);
                resetPage();
              }}
            >
              {Object.entries(filters).map(([key, label]) => (
                <option key={key} value={key}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <button
            className="text-button"
            disabled={filter === "all" && !query}
            onClick={clear}
          >
            Clear filters
          </button>
        </div>
        <h3 tabIndex={-1} ref={list}>
          <span role="status">
            {rows.length === 1
              ? "1 test"
              : (rows.length ? offset + 1 + "–" + last : 0) +
                " of " +
                rows.length +
                " tests"}
          </span>
          <span>
            {view.reference} → {view.candidate}
          </span>
        </h3>
        {!rows.length && (
          <p className="empty-state">
            {!all.length
              ? "No tests in this pool."
              : "No tests match these filters."}
          </p>
        )}
        {rows.slice(offset, last).map((item) => (
          <TestRow
            key={item.row.test}
            item={item}
            view={view}
            budget={budget}
            open={active === item.row.test}
            select={setActive}
          />
        ))}
        {rows.length > pageSize && (
          <div className="comparison-page">
            <button
              className="secondary"
              disabled={!offset}
              onClick={() => move(offset - pageSize)}
            >
              Previous
            </button>
            <span>
              Page {1 + offset / pageSize} of{" "}
              {Math.ceil(rows.length / pageSize)}
            </span>
            <button
              className="secondary"
              disabled={last === rows.length}
              onClick={() => move(last)}
            >
              Next
            </button>
          </div>
        )}
      </section>
    </>
  );
}

export default function ComparisonView() {
  const picker = useRef<HTMLInputElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [file, setFile] = useState<{ view: Comparison; name: string } | null>(
    null,
  );
  const session = useRef(0);
  const [opened, setOpened] = useState(0);
  useLayoutEffect(() => {
    if (error) trigger.current?.focus();
  }, [error, busy]);
  async function open(
    input?: File,
    atlas = false,
    example?: keyof typeof studies,
  ) {
    const id = ++session.current;
    setBusy(true);
    setError("");
    try {
      const file =
        input ??
        new File(
          [
            JSON.stringify(
              example
                ? (await studies[example].load()).default
                : atlas
                  ? (await import("./atlas-example.json")).default
                  : (await import("./lifecycle-example.json")).default,
            ),
          ],
          example
            ? studies[example].repository + " · development study"
            : "authored example",
        );
      const view = await readComparison(file);
      if (id !== session.current) return;
      setFile({ view, name: file.name });
      setOpened(id);
    } catch (cause) {
      if (id === session.current)
        setError(
          cause instanceof Error
            ? cause.message
            : "Choose a valid comparison JSON file.",
        );
    } finally {
      if (id === session.current) setBusy(false);
    }
  }
  return (
    <main
      className={
        file?.view.experiment?.atlas ? "comparison atlas-review" : "comparison"
      }
    >
      <title>CodeImpact · Offline comparison</title>
      <div className="comparison-heading">
        <div>
          <h1>Compare recommendations</h1>
          <p>
            <Icon name="shield" /> Offline experiment · Your file stays on this
            device
          </p>
        </div>
        {(file?.view.experiment?.horizon ||
          file?.view.experiment?.prism ||
          file?.view.experiment?.meridian) && (
          <button
            className="text-button"
            disabled={busy}
            onClick={() => {
              setFile(null);
              setError("");
              trigger.current?.focus();
            }}
          >
            <Icon name="back" /> All examples
          </button>
        )}
        <button
          className="primary"
          ref={trigger}
          onClick={() => picker.current?.click()}
          disabled={busy}
        >
          <Icon name="file" />
          Open comparison
        </button>
        <input
          ref={picker}
          type="file"
          tabIndex={-1}
          className="visually-hidden"
          aria-label="Comparison JSON"
          accept=".json,application/json"
          disabled={busy}
          onChange={(e) => {
            const input = e.currentTarget.files?.[0];
            if (input) void open(input);
            e.currentTarget.value = "";
          }}
        />
      </div>
      {busy && <p role="status">Checking comparison…</p>}
      {error && (
        <div role="alert" className="error">
          <Icon name="alert" />
          {error} {file && "Still showing " + file.name + "."}
        </div>
      )}
      {file?.view.experiment?.atlas ? (
        <AtlasInvestigation
          key={opened}
          view={file.view}
          fileInfo={(budget) => <FileInfo view={file.view} budget={budget} />}
        />
      ) : file ? (
        <Results key={opened} view={file.view} />
      ) : (
        <>
          <CollisionReview />
          {(
            [
              ["Atlas to Horizon", horizonExamples, "horizon", "Four"],
              ["Prism to Meridian", meridianExamples, "meridian", "Two"],
            ] as const
          ).map(([heading, examples, name, count]) => (
            <section
              key={name}
              className={"horizon-examples " + name + "-examples"}
              aria-label={heading}
            >
              <div>
                <h2>{heading}</h2>
                <p>
                  {count} development changes · Draft source judgments · Pending
                  human review
                </p>
              </div>
              <ul>
                {(Object.keys(examples) as (keyof typeof studies)[]).map(
                  (key) => {
                    const { title, repository, hint } = studies[key];
                    return (
                      <li key={key}>
                        <code>{repository}</code>
                        <p>{hint}</p>
                        <button
                          className="text-button"
                          disabled={busy}
                          onClick={() => void open(undefined, false, key)}
                        >
                          {title} <Icon name="arrow" />
                        </button>
                      </li>
                    );
                  },
                )}
              </ul>
            </section>
          ))}
          <MeridianSafety />
          <section className="atlas-start">
            <div>
              <span className="eyebrow">Atlas · Authored illustration</span>
              <h2>Which tests reach the express rate?</h2>
              <p>
                Follow a pricing fixture into the changed branch. Compare the
                recovered test with a standard delivery that skips it.
              </p>
              <button
                className="primary"
                disabled={busy}
                onClick={() => void open(undefined, true)}
              >
                Investigate rates <Icon name="arrow" />
              </button>
            </div>
            <div className="atlas-preview">
              <b>
                <Icon name="code" /> courier/rates.py
              </b>
              <code>def quote(service):</code>
              <code>{'    if service == "express":'}</code>
              <code data-side="base">{"−       return 12"}</code>
              <code data-side="head">{"+       return 18"}</code>
              <code>{"    return 4"}</code>
            </div>
          </section>
          <div className="comparison-start">
            <section className="comparison-intro">
              <span className="eyebrow">Authored example</span>
              <h2>Follow a fixture into a constructor</h2>
              <p>
                Open a six-test review. Trace a returned function, check a
                branch that skips the change and inspect a conditional pytest
                run.
              </p>
              <button
                className="primary"
                onClick={() => void open()}
                disabled={busy}
              >
                Explore example <Icon name="arrow" />
              </button>
              <p>Local, read-only illustration. No study results.</p>
            </section>
            <section className="comparison-help">
              <h2>Start with a local JSON file</h2>
              <p>
                From the project root, export a case with two engines. Choose{" "}
                <b>Open comparison</b> to inspect the result.
              </p>
              <code>
                make export-prism-comparison CASE=horizon_007
                OUTPUT=comparison.json
              </code>
              <p>
                Accepts draft meridian-comparison-v1, prism-comparison-v1,
                horizon-comparison-v1, atlas-comparison-v1,
                lifecycle-comparison-v1, semantic-comparison-v1 and
                impact-comparison-v1 files up to 8 MiB. The viewer checks
                evidence, ranks and counts. Use the offline evaluation to verify
                the recorded source.
              </p>
            </section>
          </div>
        </>
      )}
    </main>
  );
}
