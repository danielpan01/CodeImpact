import { useLayoutEffect, useRef, useState } from "react";
import { Icon } from "./Icon";
import { EdgeEvidence } from "./Evidence";
import {
  readComparison,
  type Comparison,
  type ComparisonDetail,
} from "./comparison";
import { reviewRevisions } from "./review-plan";
import "./comparison.css";

const movement = {
  enters: "Entered",
  exits: "Left selection",
  remains: "Retained",
  outside: "Outside both",
};
const pageSize = 25;
const sides = ["reference", "candidate"] as const;

function Proof({
  engine,
  detail,
}: {
  engine: string;
  detail: ComparisonDetail;
}) {
  const { witness, rank, operations, exit_reason, missing_proof, edges } =
    detail;
  return (
    <section className="comparison-proof">
      <h4>
        {engine} {rank !== null && <span>· Rank {rank}</span>}
      </h4>
      {witness ? (
        <>
          <p>
            {witness.reason} · {reviewRevisions[witness.path_revision]} ·
            Heuristic {witness.score}
          </p>
          {witness.path_revision === "mixed" && (
            <p>No single revision contains this entire path.</p>
          )}
          <ol aria-label="Test to changed dependency">
            {witness.evidence_path.map((id) => (
              <li key={id}>
                <code>{id}</code>
              </li>
            ))}
          </ol>
          {edges.length > 0 && (
            <details className="comparison-sites">
              <summary>Source locations</summary>
              {edges.map((edge, i) => (
                <div key={edge.id}>
                  <b>
                    Step {i + 1} → {i + 2}
                  </b>
                  <EdgeEvidence edge={edge} />
                </div>
              ))}
            </details>
          )}
        </>
      ) : (
        <p>No recommendation</p>
      )}
      {exit_reason && <p>{exit_reason}</p>}
      {missing_proof && <p>{missing_proof}</p>}
      {(["base", "head"] as const).map((side) => {
        const entries = Object.entries(operations[side]);
        return (
          entries.length > 0 && (
            <details className="comparison-operations" key={side}>
              <summary>
                {side === "base" ? "Base" : "Head"} operations ·{" "}
                {entries.length}
              </summary>
              {entries.map(([op, [file, start, end]]) => (
                <div key={op}>
                  {op.replaceAll("_", " ")}{" "}
                  <code>
                    {file}:{start}
                    {end !== start && "–" + end}
                  </code>
                </div>
              ))}
            </details>
          )
        );
      })}
    </section>
  );
}

function Results({ view }: { view: Comparison }) {
  const [filter, setFilter] = useState("all");
  const [query, setQuery] = useState("");
  const [offset, setOffset] = useState(0);
  const heading = useRef<HTMLHeadingElement>(null);
  const search = useRef<HTMLInputElement>(null);
  const list = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => {
    heading.current?.focus();
  }, []);
  const missed = new Set(view.candidate_scores.missed_affected);
  const term = query.toLowerCase().trim();
  const rows = view.rows.filter(
    (r) =>
      (filter === "all" ||
        filter === r.status ||
        (filter === "missed" && missed.has(r.test)) ||
        (filter === "changed" && r.reference.rank !== r.candidate.rank)) &&
      r.test.toLowerCase().includes(term),
  );
  const last = Math.min(offset + pageSize, rows.length);
  function move(next: number) {
    setOffset(next);
    list.current?.focus();
    list.current?.scrollIntoView({ block: "start" });
  }
  return (
    <>
      <div className="comparison-caption">
        <h2 ref={heading} tabIndex={-1}>
          {view.case}
        </h2>
        <p>
          {view.repository} ·{" "}
          {view.pool === "unchanged" ? "Unchanged tests" : "Whole head"} ·{" "}
          {view.budget === "all" ? "All ranks" : "Top " + view.budget}
        </p>
      </div>
      <div className="comparison-sides">
        {sides.map((side) => {
          const scores =
            view[
              side === "candidate" ? "candidate_scores" : "reference_scores"
            ];
          return (
            <section key={side} className="comparison-stats">
              <h3>
                {side === "candidate" ? "Candidate" : "Reference"}{" "}
                <code>{view[side]}</code>
              </h3>
              <div>
                <span>
                  <b>{scores.picks.length}</b>Picked
                </span>
                <span>
                  <b>{scores.affected_picks.length}</b>Affected picks
                </span>
                <span>
                  <b>{scores.missed_affected.length}</b>Missed affected
                </span>
              </div>
            </section>
          );
        })}
      </div>
      <p className="comparison-note">
        <b>Draft labels</b> reflect source review. Counts apply to this budget.
        Ranks show the full lists, with a dash for no recommendation.
      </p>
      <section className="comparison-list">
        <div className="test-toolbar">
          <label className="test-search">
            <span>Search tests</span>
            <input
              ref={search}
              type="search"
              placeholder="Test or file name…"
              value={query}
              onChange={(event) => {
                setQuery(event.target.value);
                setOffset(0);
              }}
            />
          </label>
          <label>
            <span>Show tests</span>
            <select
              value={filter}
              onChange={(event) => {
                setFilter(event.target.value);
                setOffset(0);
              }}
            >
              <option value="all">All tests</option>
              <option value="missed">Candidate missed affected</option>
              <option value="changed">Rank changed</option>
              {Object.entries(movement).map(([key, label]) => (
                <option key={key} value={key}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <button
            className="text-button"
            disabled={filter === "all" && !query}
            onClick={() => {
              setFilter("all");
              setQuery("");
              setOffset(0);
              search.current?.focus();
            }}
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
        {rows.length === 0 && (
          <p className="empty-state">
            {view.rows.length === 0
              ? "No tests in this pool."
              : "No tests match these filters."}
          </p>
        )}
        {rows.slice(offset, last).map((r) => (
          <details key={r.test} className="comparison-row">
            <summary>
              <Icon name="chevron" />
              <span>
                <code>{r.test}</code>
                <span className="comparison-labels">
                  <b className={r.status}>
                    {r.status === "exits"
                      ? r.candidate.rank === null
                        ? "No longer recommended"
                        : "Displaced"
                      : movement[r.status]}
                  </b>{" "}
                  · {r.label}
                  {missed.has(r.test) && " · missed by candidate"}
                </span>
              </span>
              <span className="comparison-rank">
                <span className="visually-hidden">Reference rank </span>
                {r.reference.rank ?? "—"} <Icon name="arrow" />{" "}
                <span className="visually-hidden">Candidate rank </span>
                {r.candidate.rank ?? "—"}
              </span>
            </summary>
            <div className="comparison-sides">
              {sides.map((side) => (
                <Proof key={side} engine={view[side]} detail={r[side]} />
              ))}
            </div>
          </details>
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
  const [session, setSession] = useState(0);
  useLayoutEffect(() => {
    if (error) trigger.current?.focus();
  }, [error]);
  async function open(input: File) {
    setBusy(true);
    setError("");
    try {
      const view = await readComparison(input);
      setFile({ view, name: input.name });
      setSession((s) => s + 1);
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Choose a valid comparison JSON file.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <main className="comparison">
      <title>CodeImpact · Offline comparison</title>
      <div className="comparison-heading">
        <div>
          <span className="eyebrow">Offline experiment</span>
          <h1>Compare recommendations</h1>
          <p>
            Read one experimental result here. Your file stays on this device
            and your analysis stays separate.
          </p>
        </div>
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
      {file ? (
        <Results key={session} view={file.view} />
      ) : (
        <section className="comparison-help">
          <h2>Start with a local JSON file</h2>
          <p>
            From the project root, export a case with the comparison command.
            Then open the file here.
          </p>
          <code>
            make compare-impact CASE=httpx_retry_sleep BUDGET=5 POOL=unchanged
            FORMAT=json &gt; comparison.json
          </code>
          <p>
            Accepts draft impact-comparison-v1 files up to 8 MiB. The viewer
            checks the file structure and ranking counts. Use the CLI to verify
            the original receipts.
          </p>
        </section>
      )}
    </main>
  );
}
