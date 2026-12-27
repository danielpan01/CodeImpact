import { useId, useLayoutEffect, useRef, useState } from "react";
import { Icon } from "./Icon";
import {
  phases,
  scenarios,
  type AtlasProof,
  type Step,
} from "./atlas-comparison";

type Revision = "base" | "head";
const names = { base: "Base", head: "Head" };
function location({ symbol, site: [line, , end] }: Step) {
  return symbol.split("::")[0] + ":" + line + (end === line ? "" : "–" + end);
}

// Python AST offsets address UTF-8 bytes. Preserve indentation and display
// only the first recorded line of a multiline site, never inferred source.
export function Excerpt({ step }: { step: Step }) {
  const {
    snippet,
    site: [line, start, end, stop],
  } = step;
  if (snippet === null) return <>No excerpt recorded</>;
  if (start === null || stop === null) return <>{snippet}</>;
  const bytes = new TextEncoder().encode(snippet);
  const edge = line === end ? stop : bytes.length;
  // Each slice comes from the middle of source. A leading U+FEFF inside
  // the slice is literal data rather than a file-level byte order mark.
  const decoder = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });
  const decode = (i: number, j?: number) =>
    decoder.decode(bytes.subarray(i, j));
  return (
    <>
      {decode(0, start)}
      <mark>{decode(start, edge)}</mark>
      {decode(edge)}
    </>
  );
}

function SourceDialog({
  step,
  revision,
  title,
  back,
}: {
  step: Step;
  revision: Revision;
  title: string;
  back: () => void;
}) {
  const heading = useId();
  const dialog = useRef<HTMLDialogElement>(null);
  useLayoutEffect(() => {
    const node = dialog.current!;
    const previous = document.activeElement,
      y = window.scrollY;
    node.showModal();
    return () => {
      node.close();
      if (previous instanceof HTMLElement)
        previous.focus({ preventScroll: true });
      window.scrollTo(0, y);
    };
  }, []);
  const [line, start, end, stop] = step.site;
  return (
    <dialog
      className="lifecycle-dialog atlas-source"
      ref={dialog}
      aria-labelledby={heading}
      onCancel={(e) => {
        e.preventDefault();
        back();
      }}
    >
      <span>
        {names[revision]} revision · {title}
      </span>
      <h3 id={heading}>{location(step)}</h3>
      <code>{step.symbol}</code>
      <pre>
        <Excerpt step={step} />
      </pre>
      {start !== null && (
        <small>
          UTF-8 byte range {line}:{start} – {end}:{stop} · end exclusive
          {line !== end && " · first line shown"}
        </small>
      )}
      <p>{step.detail}</p>
      <button className="secondary" onClick={back}>
        <Icon name="back" /> Back to evidence
      </button>
    </dialog>
  );
}

export function AtlasTimeline({ proof }: { proof: AtlasProof }) {
  const [revision, setRevision] = useState<Revision>("head");
  const [active, show] = useState<Step | null>(null);
  const bypass = proof.action === "exclude";
  const title = (step: Step) =>
    step.phase === "operation" && bypass
      ? "Bypassed expression"
      : step.phase === "storage" && proof.kind === "callable"
        ? "Stored value"
        : phases[step.phase];
  const name = useId();
  useLayoutEffect(() => {
    // Keep the file, identifiers and search terms out of URLs and history.
    const dismiss = () => show(null);
    window.addEventListener("popstate", dismiss);
    return () => window.removeEventListener("popstate", dismiss);
  }, []);
  function back() {
    if (history.state?.atlasSource === name) history.back();
    else show(null);
  }
  return (
    <>
      {proof.assumptions.map((id) => (
        <aside className="atlas-condition" key={id}>
          <b>Conditional · {id}</b> {scenarios[id]}
        </aside>
      ))}
      <div className="atlas-terminal">
        <h4>
          {bypass ? "Bypassed change" : "Changed operation"}{" "}
          <code>{proof.head!.at(-1)!.symbol}</code>
        </h4>
        {(["base", "head"] as const).map((rev) => {
          const step = proof[rev]!.at(-1)!;
          return (
            <div key={rev} data-side={rev}>
              <span>
                {names[rev]} · L{step.site[0]}
              </span>
              <code>
                <Excerpt step={step} />
              </code>
            </div>
          );
        })}
      </div>
      <div className="atlas-heading">
        <h4>{bypass ? "Bypass evidence" : "Execution evidence"}</h4>
        <div role="group" aria-label="Source revision">
          {(["base", "head"] as const).map((rev) => (
            <button
              key={rev}
              aria-pressed={revision === rev}
              onClick={() => setRevision(rev)}
            >
              {names[rev]}
            </button>
          ))}
        </div>
      </div>
      <ol className="atlas-steps" aria-label={names[revision] + " evidence"}>
        {proof[revision]!.map((step, i) => (
          <li key={i} data-phase={step.phase} data-bypass={bypass}>
            <button
              aria-haspopup="dialog"
              onClick={(event) => {
                event.currentTarget.focus({ preventScroll: true });
                history.pushState({ atlasSource: name }, "");
                show(step);
              }}
            >
              <span aria-hidden="true">{i + 1}</span>
              <span>
                <b>{title(step)}</b> <code>{location(step)}</code>
                <span>{step.detail}</span>
              </span>
              <Icon name="chevron" />
            </button>
          </li>
        ))}
      </ol>
      {active && (
        <SourceDialog
          step={active}
          revision={revision}
          title={title(active)}
          back={back}
        />
      )}
    </>
  );
}
