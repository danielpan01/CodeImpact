import {
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { Icon } from "./Icon";
import { historical } from "./atlas-comparison";
import { AtlasTimeline } from "./AtlasTimeline";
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
                  ? "Safe Runner"
                  : "Atlas · " + view.candidate}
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
          Safe Runner {rank(reference)} → Atlas {rank(candidate)}
        </span>
      </div>
      <h3 tabIndex={-1}>{name}</h3>
      <code>{path}</code>
      {candidate.rank && !item.matches.selected && (
        <p>
          Outside the current budget. Atlas still recommends this test at rank{" "}
          {candidate.rank}.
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
      {atlas && <AtlasTimeline proof={atlas} />}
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
              engine={view[side]}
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
    heading.current?.focus({ preventScroll: true });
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
          Atlas {omitted === 1 ? "pick" : "picks"} beyond budget · {fallbacks}{" "}
          import {fallbacks === 1 ? "fallback" : "fallbacks"} selected. Keep the
          full suite.
        </p>
        {fileInfo(budget)}
      </div>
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
                <span>Safe Runner → Atlas</span>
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
