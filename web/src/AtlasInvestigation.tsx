import {
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { Icon } from "./Icon";
import { historical } from "./atlas-comparison";
import { AtlasTimeline, Excerpt } from "./AtlasTimeline";
import { ComparisonProof } from "./ComparisonProof";
import {
  sides,
  totals,
  type Comparison,
  type ComparisonDetail,
  type Budget,
} from "./comparison";
import { reviewLimits } from "./test-review";
import {
  filters,
  reviewRows,
  type Filter,
  type selection,
} from "./comparison-selection";
import "./atlas.css";

type Item = ReturnType<typeof selection>;
const shortcuts = [
  ["recovered", "Recovered"],
  ["removed", "Removed"],
  ["stronger", "Stronger"],
  ["missed", "Missed"],
  ["noisy", "Unaffected picks"],
  ["unknown", "Uncertain"],
  ["conditional", "Conditional"],
] as const;
const pageSize = 40;
const engines = (view: Comparison) =>
  view.experiment?.meridian
    ? ["Prism", "Meridian"]
    : view.experiment?.prism
      ? ["Horizon", "Prism"]
      : view.experiment?.horizon
        ? ["Atlas", "Horizon"]
        : ["Safe Runner", "Atlas"];
const rank = (d: ComparisonDetail) => (d.rank ? "#" + d.rank : "—");
const fallback = (d: ComparisonDetail) =>
  !d.atlas && d.witness?.reason === "Conservative module/import dependency";
function mechanism(detail: ComparisonDetail) {
  if (detail.atlas?.action === "exclude") return "Bypass";
  if (detail.scenario || detail.atlas?.assumptions.length)
    return "Conditional path";
  if (detail.atlas) return "Source path";
  if (fallback(detail)) return "Import fallback";
  return detail.witness?.reason ?? "No recommendation";
}

function description({ matches: m, label, row }: Item) {
  if (m.removed) return "Removed";
  if (m.missed) return "Missed";
  if (m.stronger) return "Stronger evidence";
  if (m.weaker) return "Weaker evidence";
  if (m.noisy) return "Selected";
  if (m.unknown)
    return m.selected
      ? "Selected"
      : row.candidate.rank
        ? "Outside budget"
        : "No pick";
  return label;
}

function Metrics({ view, budget }: { view: Comparison; budget: Budget }) {
  return (
    <div className="atlas-stats">
      {sides.map((side) => {
        const { picked, affected, unaffected, missed } = totals(
          view.rows,
          side,
          budget,
        ).counts;
        const ratio = (den: number) => (den ? affected + "/" + den : "—");
        return (
          <section key={side}>
            <h3>
              {side === "reference" ? "Reference" : "Experimental"}{" "}
              <b>
                {side === "reference"
                  ? engines(view)[0]
                  : engines(view)[1] + " · " + view.candidate}
              </b>
            </h3>
            <dl>
              <div>
                <dt>Picked</dt>
                <dd>{picked}</dd>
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
      })}
    </div>
  );
}

function Investigation({
  item,
  view,
  budget,
  dismiss,
}: {
  item: Item;
  view: Comparison;
  budget: Budget;
  dismiss: () => void;
}) {
  const { test, label, candidate, reference, rationale } = item.row;
  const [path, name] = test.split("::");
  const [technical, setTechnical] = useState(false);
  const { atlas, missing_proof } = candidate;
  return (
    <section
      className="atlas-detail"
      aria-label="Test investigation"
      onKeyDown={(e) => {
        if (e.key === "Escape" && !document.querySelector("dialog[open]")) {
          e.preventDefault();
          dismiss();
        }
      }}
    >
      <button className="atlas-return text-button" onClick={dismiss}>
        <Icon name="back" /> Back to tests
      </button>
      <div className="atlas-heading">
        <span className="eyebrow">
          {description(item)} · {mechanism(candidate)}
          {rationale === atlas?.reason && " · " + label}
        </span>
        <span>
          {engines(view)[0]} {rank(reference)} → {engines(view)[1]}{" "}
          {rank(candidate)}
        </span>
      </div>
      <h3 tabIndex={-1}>{name}</h3>
      <code>{path}</code>
      {candidate.rank && !item.matches.selected && (
        <p>
          Outside the current budget. {engines(view)[1]} still recommends this
          test at rank {candidate.rank}.
        </p>
      )}
      {atlas && <p className="atlas-reason">{atlas.reason}</p>}
      {missing_proof && (
        <div className="atlas-gap">
          <b>Unresolved prerequisite</b> {missing_proof}
        </div>
      )}
      {!atlas && candidate.witness && (
        <div className="atlas-dependency">
          <b>{candidate.witness.reason}</b>
          <p>
            {fallback(candidate)
              ? "This path connects modules. It cannot establish that the edited operation runs."
              : item.row.direct
                ? "The test definition itself changed."
                : "Review the recorded graph path and revision sites below."}
          </p>
          <ol>
            {candidate.witness.evidence_path.map((id) => (
              <li key={id}>
                <code>{id}</code>
              </li>
            ))}
          </ol>
          {candidate.witness.path_revision === "mixed" && (
            <p>No single revision contains this entire path.</p>
          )}
        </div>
      )}
      {!atlas && !candidate.witness && !missing_proof && (
        <p>No dependency or first unsupported step was recorded.</p>
      )}
      {rationale !== atlas?.reason && (
        <div className="atlas-label">
          <b>
            {view.experiment?.population === "illustration"
              ? "Example"
              : "Draft source judgment"}{" "}
            · {label}
          </b>
          {rationale && rationale !== atlas?.reason && <span>{rationale}</span>}
          {!rationale && <span>No source rationale recorded.</span>}
        </div>
      )}
      {candidate.scenario && (
        <aside className="atlas-condition">
          <b>Inherited condition · {candidate.scenario}</b>
          {historical[candidate.scenario]}
        </aside>
      )}
      {view.experiment?.horizon && item.matches.conditional && (
        <p className="atlas-condition">
          {reference.rank
            ? "Compare the recorded condition with the baseline path before relying on this result."
            : "Without the listed assumption, this path does not support a new selection."}
        </p>
      )}
      {atlas && (
        <AtlasTimeline
          proof={atlas}
          prism={view.experiment?.prism || view.experiment?.meridian}
          changed={item.matches.added || item.matches.removed}
        />
      )}
      {candidate.routes && (
        <details className="horizon-cut">
          <summary>All bypassed operations</summary>
          {(["base", "head"] as const).map((rev) => {
            const route = candidate.routes![rev];
            return (
              <section key={rev}>
                <h4>
                  {rev === "base" ? "Base" : "Head"} · {route.cut}
                </h4>
                <p>
                  Dispatcher <code>{route.provider}</code>
                </p>
                <ol>
                  {route.operations.map((s) => (
                    <li key={s.symbol}>
                      <code>{s.symbol}</code> · L{s.site[0]}
                      {s.site[0] !== s.site[2] && "–" + s.site[2]}
                      {s.snippet && (
                        <div>
                          <code>
                            <Excerpt step={s} />
                          </code>
                        </div>
                      )}
                    </li>
                  ))}
                </ol>
              </section>
            );
          })}
        </details>
      )}
      <details
        className="atlas-records"
        onToggle={(e) => setTechnical(e.currentTarget.open)}
      >
        <summary>Compare engine records</summary>
        {technical &&
          sides.map((side) => (
            <ComparisonProof
              key={side}
              side={side}
              engine={
                view.experiment?.prism || view.experiment?.meridian
                  ? engines(view)[side === "reference" ? 0 : 1] +
                    " · " +
                    view.candidate
                  : view[side]
              }
              detail={item.row[side]}
              budget={budget}
            />
          ))}
      </details>
    </section>
  );
}

export function AtlasInvestigation({
  view,
  fileInfo,
}: {
  view: Comparison;
  fileInfo: (budget: Budget) => ReactNode;
}) {
  const [budget, setBudget] = useState(view.budget),
    [query, setQuery] = useState(""),
    [filter, setFilter] = useState<Filter>("all");
  const [offset, setOffset] = useState(0),
    [selected, setSelected] = useState<string | null>(null);
  const [drill, setDrill] = useState(false);
  const all = useMemo(() => reviewRows(view.rows, budget), [view, budget]);
  const term = query.trim().toLowerCase();
  const rows = useMemo(
    () =>
      all.filter(
        (item) =>
          item.matches[filter] && item.row.test.toLowerCase().includes(term),
      ),
    [all, term, filter],
  );
  const page = rows.slice(offset, offset + pageSize);
  const chosen = page.find((i) => i.row.test === selected) ?? page[0];
  const heading = useRef<HTMLHeadingElement>(null),
    workspace = useRef<HTMLDivElement>(null),
    search = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const narrow = () => matchMedia("(max-width:899px)").matches;
  const demo = view.experiment?.population === "illustration";
  const [focus, moveFocus] = useState<"list" | "details" | null>(null);
  useLayoutEffect(() => {
    // Mobile WebKit can keep the old example list's scroll offset even
    // when the result title receives keyboard focus. Only on a new view.
    const title = heading.current;
    if (!title) return;
    title.focus({ preventScroll: true });
    const bounds = title.getBoundingClientRect();
    if (bounds.top < 0 || bounds.bottom > window.innerHeight)
      title.scrollIntoView({ block: "center", behavior: "instant" });
  }, []);
  useLayoutEffect(() => {
    if (!focus) return;
    if (focus === "details") {
      const title =
        workspace.current?.querySelector<HTMLElement>(".atlas-detail h3");
      title?.focus({ preventScroll: true });
      if (narrow())
        workspace.current
          ?.querySelector(".atlas-detail")
          ?.scrollIntoView({ block: "start" });
      else title?.scrollIntoView({ block: "nearest" });
    } else {
      // A budget, filter or page change can replace the selected row without
      // a click. Return to the new selection in the rendered list.
      list.current
        ?.querySelector<HTMLButtonElement>('button[aria-current="true"]')
        ?.focus();
    }
    moveFocus(null);
  }, [focus]);
  function reset(next = 0) {
    setDrill(false);
    setSelected(null);
    setOffset(next);
    if (list.current) list.current.scrollTop = 0;
  }
  function filterBy(value: Filter) {
    reset();
    setFilter(value);
  }
  const omitted = all.filter(
    ({ row, matches }) => row.candidate.rank !== null && !matches.selected,
  ).length;
  const fallbacks = all.filter(
    ({ row, matches }) => matches.selected && fallback(row.candidate),
  ).length;
  return (
    <>
      <div className="comparison-caption atlas-caption">
        <div>
          <h2 ref={heading} tabIndex={-1}>
            {view.repository}
          </h2>
          <p>
            {view.case} ·{" "}
            {view.pool === "unchanged" ? "Unchanged tests" : "Whole head"} ·{" "}
            {all.length} {all.length === 1 ? "test" : "tests"}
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
                  reset();
                  setBudget(k);
                }}
              >
                {k === "all" ? "All" : k}
              </button>
            ))}
          </div>
        </div>
      </div>
      <Metrics view={view} budget={budget} />
      <div className="atlas-caption atlas-note">
        <p>
          <b>{demo ? "Authored illustration" : "Draft source review"}</b> ·{" "}
          {demo ? "No measured results." : "Pending human review."} {omitted}{" "}
          {engines(view)[1]} {omitted === 1 ? "pick" : "picks"} beyond budget ·{" "}
          {fallbacks} import {fallbacks === 1 ? "fallback" : "fallbacks"}{" "}
          selected. Keep the full suite.
        </p>
        {fileInfo(budget)}
      </div>
      {view.experiment?.meridian && (
        <details className="horizon-boundary">
          <summary>Meridian v1 · Projection matched · Offline only</summary>
          <p>
            Both engines use the {view.candidate} comparison. The browser
            checked ranks, ranges and the installed study identity. Independent
            offline verification reconstructs new claims against both snapshots.
            Run <code>make audit-meridian</code> to replay it.
          </p>
          <p>
            The timeline shows source facts. Conditional paths depend on every
            listed assumption. An unresolved prerequisite marks the limit of the
            search. A bypass lists possible calls in source order and keeps the
            original Prism evidence under Compare engine records.
          </p>
        </details>
      )}
      {view.experiment?.prism && (
        <details className="horizon-boundary">
          <summary>Prism v1 · Projection matched · Offline only</summary>
          <p>
            Both engines use the {view.candidate} comparison. Prism keeps the
            order of retained tests and appends new recommendations. A
            withdrawal preserves the Horizon path under Compare engine records.
          </p>
          <p>
            The reader checked the file against the bundled study, including
            ranks and source ranges. Use offline replay to check the source.
            Conditional paths require every listed assumption. Static paths
            cannot establish execution or failure.
          </p>
        </details>
      )}
      {view.experiment?.horizon && (
        <details className="horizon-boundary">
          <summary>Horizon v1 · Projection matched · Offline only</summary>
          <p>
            <strong>Horizon v1 is ineligible for release.</strong> All 34 orders
            tied on the 25 supported prospective projects. Independent authored
            checks also contradicted several proof assumptions.
          </p>
          <p>
            This local reader matched the bundled projection and checked the
            recorded ranks, paths and ranges. It cannot verify upstream source
            or runner configuration. Use the offline replay for source
            validation. The research choices do not affect ordinary analysis.
          </p>
          <p>
            Limits include 8 MiB per comparison, 10,000 tests and 32 timeline
            steps per revision. A missing proof leaves the result unresolved.
            Review the entire suite.
          </p>
          <p>
            Promotion also requires fresh gains, no protected losses, owner
            approval and resource checks against every reference. Median
            overhead limits are 25% for python-aioretry, 20% for Riprova and 10%
            for Traitlets. The maximum additional peak RSS is 12 MiB. A single
            comparison cannot establish release eligibility.
          </p>
        </details>
      )}
      {view.experiment?.coverage &&
        !view.rows.some((r) => !r.direct && r.candidate.rank) && (
          <aside className="horizon-questions" aria-label="Review assistance">
            <h3>No unchanged recommendations</h3>
            <p>
              {view.experiment.coverage} Keep the full suite in your review.
            </p>
            {!!view.experiment.questions?.length && (
              <details>
                <summary>
                  Unresolved questions outside the queue (
                  {view.experiment.questions.length})
                </summary>
                <p>
                  Head-only clues. These locations establish neither a path to
                  the change nor a safe omission.
                </p>
                <ol>
                  {view.experiment.questions.map((step) => {
                    const index = rows.findIndex(
                      (item) => item.row.test === step.symbol,
                    );
                    const action =
                      index < 0 ? "Clear filters and open" : "Open test";
                    return (
                      <li key={step.symbol}>
                        <code>{step.symbol}</code> · Head L{step.site[0]}–
                        {step.site[2]}
                        {step.snippet && (
                          <pre>
                            <Excerpt step={step} />
                          </pre>
                        )}
                        <p>{step.detail}</p>
                        <button
                          className="text-button"
                          aria-label={action + " " + step.symbol}
                          onClick={() => {
                            let row = index;
                            if (row < 0) {
                              setQuery("");
                              setFilter("all");
                              row = all.findIndex(
                                (item) => item.row.test === step.symbol,
                              );
                            }
                            setOffset(Math.floor(row / pageSize) * pageSize);
                            setSelected(step.symbol);
                            setDrill(true);
                            moveFocus("details");
                          }}
                        >
                          {action} <Icon name="arrow" />
                        </button>
                      </li>
                    );
                  })}
                </ol>
              </details>
            )}
          </aside>
        )}
      <div className="atlas-workspace" data-drill={drill} ref={workspace}>
        <div className="atlas-toolbar">
          <div
            className="atlas-facets"
            role="group"
            aria-label="Review shortcuts"
          >
            {shortcuts.map(([key, title]) => (
              <button
                key={key}
                aria-pressed={key === filter}
                onClick={() => filterBy(key === filter ? "all" : key)}
              >
                {title} <b>{all.filter((item) => item.matches[key]).length}</b>
              </button>
            ))}
          </div>
          <div className="test-toolbar">
            <label className="test-search">
              <span>Search tests</span>
              <input
                ref={search}
                type="search"
                placeholder="Test or file name…"
                value={query}
                onChange={(e) => {
                  reset();
                  setQuery(e.target.value);
                }}
              />
              <Icon name="search" />
            </label>
            <label>
              <span>Show tests</span>
              <select
                value={filter}
                data-active={filter !== "all"}
                onChange={(e) => filterBy(e.target.value as Filter)}
              >
                {Object.entries(filters).map(([key, title]) => (
                  <option key={key} value={key}>
                    {title}
                  </option>
                ))}
              </select>
            </label>
            <button
              className="text-button"
              disabled={!query && filter === "all"}
              onClick={() => {
                filterBy("all");
                setQuery("");
                search.current?.focus();
              }}
            >
              Clear filters
            </button>
          </div>
        </div>
        {page.length > 0 ? (
          <div className="atlas-grid">
            <div className="atlas-queue">
              <h3>
                <span role="status">
                  {rows.length === 1 ? (
                    "1 test"
                  ) : (
                    <>
                      {offset + 1}–{offset + page.length} of {rows.length} tests
                    </>
                  )}
                </span>
                <span>{engines(view).join(" → ")}</span>
              </h3>
              <div className="atlas-rows" ref={list}>
                {page.map((item) => {
                  const { row } = item;
                  const [path, name] = row.test.split("::");
                  const active = item === chosen;
                  return (
                    <button
                      key={row.test}
                      className="atlas-row"
                      aria-current={active ? "true" : undefined}
                      onKeyDown={(event) => {
                        const n = event.key;
                        if (
                          !["Home", "End", "ArrowUp", "ArrowDown"].includes(n)
                        )
                          return;
                        event.preventDefault();
                        const button = event.currentTarget;
                        const next =
                          n === "Home"
                            ? list.current?.firstElementChild
                            : n === "End"
                              ? list.current?.lastElementChild
                              : n === "ArrowUp"
                                ? button.previousElementSibling
                                : button.nextElementSibling;
                        if (next instanceof HTMLButtonElement) next.focus();
                      }}
                      onClick={() => {
                        setSelected(row.test);
                        setDrill(true);
                        moveFocus("details");
                      }}
                    >
                      <b>{name}</b>
                      <code>{path}</code>
                      <span
                        data-tone={
                          item.matches.recovered || item.matches.stronger
                            ? "new"
                            : item.matches.missed || item.matches.noisy
                              ? "inspect"
                              : "normal"
                        }
                      >
                        {description(item)} · {row.label}
                      </span>
                      <span>
                        {rank(row.reference)} → {rank(row.candidate)}
                      </span>
                    </button>
                  );
                })}
              </div>
              {rows.length > pageSize && (
                <div className="comparison-page">
                  {[-1, 1].map((delta) => (
                    <button
                      className="secondary"
                      key={delta}
                      disabled={
                        delta < 0
                          ? !offset
                          : offset + page.length === rows.length
                      }
                      onClick={() => {
                        reset(offset + delta * pageSize);
                        moveFocus("list");
                      }}
                    >
                      {delta < 0 ? "Previous" : "Next"}
                    </button>
                  ))}
                </div>
              )}
            </div>
            <Investigation
              key={chosen.row.test}
              item={chosen}
              view={view}
              budget={budget}
              dismiss={() => {
                setDrill(false);
                moveFocus("list");
              }}
            />
          </div>
        ) : (
          <div className="empty-state" role="status">
            <Icon name="search" />
            <h3>
              {all.length
                ? "No tests match these filters."
                : "No tests in this pool."}
            </h3>
            {!!all.length && (
              <p>Clear the search or choose a different review filter.</p>
            )}
          </div>
        )}
      </div>
    </>
  );
}
