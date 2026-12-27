import { useRef, useState } from "react";
import probe from "./horizon-collision.json" with { type: "json" };
import { Icon } from "./Icon";
import "./horizon.css";

// A separately replayed authored counterexample. It is neither a study case
// nor a general-purpose interpreter for import traces supplied by a file.
export function CollisionReview() {
  const dialog = useRef<HTMLDialogElement>(null);
  const button = useRef<HTMLButtonElement>(null);
  const [revision, show] = useState<"base" | "head">("head");
  const source = probe.files[revision];
  const original = probe.prior;
  const paths = [
    "market/__init__.py",
    "market/compute.py",
    "market/apps.py",
    "tests/test_volume.py",
  ] as const;
  return (
    <>
      <section className="horizon-intro">
        <div>
          <span className="eyebrow">Horizon · Authored safety regression</span>
          <h2>One import, two possible bindings</h2>
          <p>
            See how loading a child module invalidated an earlier decision to
            withhold a test.
          </p>
        </div>
        <button
          className="secondary"
          aria-haspopup="dialog"
          ref={button}
          onClick={() => dialog.current?.showModal()}
        >
          Inspect collision <Icon name="arrow" />
        </button>
      </section>
      <dialog
        ref={dialog}
        className="collision-review"
        aria-labelledby="collision-title"
        onClose={() => button.current?.focus()}
      >
        <header>
          <div>
            <span className="eyebrow">
              Authored counterexample · No measured accuracy
            </span>
            <h2 id="collision-title">When an import replaces a function</h2>
            <code>{original.test}</code>
          </div>
          <button
            className="icon-button"
            aria-label="Close collision"
            onClick={() => dialog.current?.close()}
          >
            <Icon name="close" />
          </button>
        </header>
        <div className="collision-delta">
          <section>
            <h3>Atlas removed this test</h3>
            <p>
              Its proof resolved <code>count</code> to{" "}
              <code>{original.claimed_bindings[revision][0]}</code>. That
              function returns a length. The proof missed an implicit
              assignment.
            </p>
          </section>
          <section>
            <h3>Horizon keeps the fallback</h3>
            <p>
              Loading <code>market.apps</code> can replace the package attribute{" "}
              <code>apps</code>. The test can then call <code>submit</code> and
              the returned <code>label</code>. The import alone cannot prove
              execution.
            </p>
          </section>
        </div>
        <div className="collision-heading">
          <strong>Competing providers</strong>
          <div className="comparison-budget" role="group" aria-label="Revision">
            <div>
              {(["base", "head"] as const).map((side) => (
                <button
                  key={side}
                  aria-pressed={revision === side}
                  onClick={() => show(side)}
                >
                  {side === "base" ? "Base" : "Head"}
                </button>
              ))}
            </div>
          </div>
        </div>
        <div className="collision-source">
          {paths.map((path) => (
            <section key={path}>
              <h4>{path}</h4>
              <pre>{source[path].trimEnd()}</pre>
            </section>
          ))}
        </div>
        <div className="collision-reason">
          <b>Original conservative path · both revisions</b>
          <code>{original.prior.evidence_path.join(" → ")}</code>
          <details>
            <summary>Why verification stopped</summary>
            <p>{probe.reason}</p>
          </details>
        </div>
      </dialog>
    </>
  );
}
