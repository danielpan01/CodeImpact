import { useId, useLayoutEffect, useRef, useState } from "react";
import { Icon } from "./Icon";
import { transitions, type Trace, type Step } from "./lifecycle-comparison";

type Revision = "base" | "head";
const names = { base: "Base", head: "Head" };
const location = ({ site: [path, start, end] }: Step) =>
  path + ":" + start + (end === start ? "" : "–" + end);

function SiteDialog({
  step,
  revision,
  title,
  onBack,
}: {
  step: Step;
  revision: Revision;
  title: string;
  onBack: () => void;
}) {
  const heading = useId();
  const ref = useRef<HTMLDialogElement>(null);
  useLayoutEffect(() => {
    const modal = ref.current!;
    const trigger = document.activeElement;
    const previous = window.scrollY;
    modal.showModal();
    return () => {
      modal.close();
      if (trigger instanceof HTMLElement)
        trigger.focus({ preventScroll: true });
      window.scrollTo(0, previous);
    };
  }, []);
  return (
    <dialog
      ref={ref}
      className="lifecycle-dialog"
      aria-labelledby={heading}
      onKeyDown={(e) => {
        if (e.key === "Escape") {
          e.preventDefault();
          e.stopPropagation();
          onBack();
        }
      }}
      onCancel={(e) => {
        e.preventDefault();
        onBack();
      }}
    >
      <span>
        {names[revision]} revision · {title}
      </span>
      <h3 id={heading}>{location(step)}</h3>
      <code>{step.symbol}</code>
      {step.excerpt ? (
        <>
          <p>First line at this site</p>
          <pre>{step.excerpt}</pre>
        </>
      ) : (
        <p>No excerpt available for this site.</p>
      )}
      <p>{step.detail}</p>
      <button className="secondary" onClick={onBack}>
        <Icon name="back" />
        Back to evidence
      </button>
    </dialog>
  );
}

export function LifecycleEvidence({
  side,
  trace,
  removed,
}: {
  side: "reference" | "candidate";
  trace: Trace;
  removed: boolean;
}) {
  const [revision, setRevision] = useState<Revision>("head");
  const [selected, setSelected] = useState<Step | null>(null);
  const assumption = trace.contract;
  const title = (step: Step) =>
    removed && step.kind === "operation"
      ? "Bypassed operation"
      : transitions[step.kind];
  return (
    <div className="lifecycle-evidence">
      <section>
        <div className="lifecycle-heading">
          <b>
            {side === "reference" ? "Reference" : "Candidate"} ·{" "}
            {removed ? "Bypass proof" : "Lifecycle evidence"}
          </b>
          <div
            role="group"
            aria-label={
              (side === "reference" ? "Reference" : "Candidate") +
              " source revision"
            }
          >
            {(["base", "head"] as const).map((rev) => (
              <button
                type="button"
                key={rev}
                aria-pressed={revision === rev}
                onClick={() => setRevision(rev)}
              >
                {names[rev]}
              </button>
            ))}
          </div>
        </div>
        <ol className="lifecycle-steps" aria-label={names[revision] + " proof"}>
          {trace[revision].map((step, index) => (
            <li key={index} data-kind={step.kind}>
              <button
                onClick={(e) => {
                  e.currentTarget.focus({ preventScroll: true });
                  setSelected(step);
                }}
              >
                <span>
                  <b>{title(step)}</b>
                  <code>{location(step)}</code>
                </span>
                <span>{step.detail}</span>
              </button>
            </li>
          ))}
        </ol>
      </section>
      <div className="terminal-review">
        {assumption && (
          <div className="lifecycle-contract">
            <b>Conditional delivery</b>
            <p>
              Requires an enabled reporting plugin on the pytest controller.
              Worker execution and session completion are outside this proof.
            </p>
            <details>
              <summary>Framework assumptions</summary>
              <p>
                {assumption.id} · pytest {assumption.pytest} · pluggy{" "}
                {assumption.pluggy} · pytest-xdist {assumption.xdist} ·
                pytest-metadata {assumption.metadata}
              </p>
            </details>
          </div>
        )}

        <b>{removed ? "Bypassed operation" : "Changed operation"}</b>
        <code>{trace.head.at(-1)!.symbol}</code>
        {(["base", "head"] as const).map((rev) => {
          const end = trace[rev].at(-1)!;
          return (
            <div key={rev} className={"terminal-site " + rev}>
              <b>{names[rev]}</b> <code>{location(end)}</code>
              {end.excerpt ? (
                <pre>{end.excerpt}</pre>
              ) : (
                <p>No excerpt available.</p>
              )}
            </div>
          );
        })}
        <p>
          Each preview shows the first line at the recorded site. Select any
          step to inspect its source location.
        </p>
      </div>
      {selected && (
        <SiteDialog
          step={selected}
          title={title(selected)}
          revision={revision}
          onBack={() => setSelected(null)}
        />
      )}
    </div>
  );
}
