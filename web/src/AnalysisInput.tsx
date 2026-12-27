import { useLayoutEffect, useState, useRef, type RefObject } from "react";
import { maxReportMiB } from "./saved-report";
import { Icon } from "./Icon";

export function AnalysisInput({
  busy,
  prUrl,
  setPrUrl,
  onPR,
  onDemo,
  onUpload,
  onOpenSaved,
  fileError,
  openingFile,
  onClose,
  inputRef,
  snapshotButtonRef,
  invalidPR,
  accessRequired,
  accessKey,
  setAccessKey,
}: {
  busy: boolean;
  prUrl: string;
  setPrUrl: (url: string) => void;
  onPR: () => void;
  onDemo: () => void;
  onUpload: (file: File) => void;
  onOpenSaved: (file: File) => void;
  fileError: string;
  openingFile: boolean;
  onClose?: () => void;
  inputRef: RefObject<HTMLInputElement | null>;
  snapshotButtonRef: RefObject<HTMLButtonElement | null>;
  invalidPR: boolean;
  accessRequired: boolean;
  accessKey: string;
  setAccessKey: (key: string) => void;
}) {
  const fileInput = useRef<HTMLInputElement>(null);
  const savedInput = useRef<HTMLInputElement>(null);
  const savedButton = useRef<HTMLButtonElement>(null);
  useLayoutEffect(() => {
    if (fileError) savedButton.current?.focus();
  }, [fileError]);
  const [dropError, setDropError] = useState(false);
  const keyInput = useRef<HTMLInputElement>(null);
  // Put the offline demonstration within reach on the first phone screen.
  // While a review is open, keep the existing file-first tab sequence.
  const demo = (
    <div>
      <Icon name="impact" />
      <div>
        <strong>Try a discount change</strong>
        <p>Four tests, three recommendations. No GitHub access needed.</p>
      </div>
      <button className="secondary" disabled={busy} onClick={onDemo}>
        Load demo
      </button>
    </div>
  );
  return (
    <section className="analysis-input" aria-label="New analysis">
      <div className="input-heading">
        <div>
          <span className="entry-mark">
            <Icon name="impact" />
          </span>
          <span className="eyebrow">Python change analysis</span>
          <h1>Start with a change.</h1>
          <p>
            See which Python tests depend on an edit. Follow the evidence to the
            changed line.
          </p>
          <figure className="entry-example">
            <figcaption>
              <Icon name="branch" /> Checkout demo
            </figcaption>
            <ol>
              {[
                "test_create_order",
                "create_order",
                "checkout",
                "discount",
              ].map((name, i) => (
                <li key={name}>
                  <span>{i === 0 ? "Test" : i === 3 ? "Edited" : "Call"}</span>
                  <code>{name}</code>
                </li>
              ))}
            </ol>
            <pre>
              <del>− return total * 0.10</del>
              <ins>+ return total * 0.15</ins>
            </pre>
          </figure>
          <p className="offline-link">
            Compare research engines separately in the{" "}
            <a href="/?compare" target="_blank" rel="noreferrer">
              offline viewer <Icon name="external" />
            </a>
            .
          </p>
        </div>
        {onClose && (
          <button
            className="icon-button"
            aria-label="Close analysis input"
            onClick={onClose}
            disabled={busy}
          >
            <Icon name="close" />
          </button>
        )}
      </div>
      <div className="input-body">
        {accessRequired && (
          <div className="pilot-access">
            <div>
              <label htmlFor="pilot-key">Pilot access key</label>
              <p id="pilot-key-help">
                For your own analyses. Kept only in this tab’s memory; the demo
                is public.
              </p>
            </div>
            <input
              id="pilot-key"
              ref={keyInput}
              type="password"
              value={accessKey}
              onChange={(event) => setAccessKey(event.target.value)}
              maxLength={256}
              autoComplete="off"
              spellCheck={false}
              aria-describedby="pilot-key-help"
              disabled={busy}
            />
            {accessKey && (
              <button
                className="secondary"
                disabled={busy}
                onClick={() => {
                  setAccessKey("");
                  keyInput.current?.focus();
                }}
              >
                Clear key
              </button>
            )}
          </div>
        )}
        <form
          className="pr-form"
          aria-label="Analyze a public GitHub pull request"
          onSubmit={(event) => {
            event.preventDefault();
            onPR();
          }}
        >
          <label htmlFor="pr-url">Analyze a GitHub pull request</label>
          <p id="pr-help">
            Public GitHub PRs only. CodeImpact reads Python source without
            executing it.
          </p>
          <button
            className="text-button sample-pr"
            type="button"
            disabled={busy}
            onClick={() => {
              setPrUrl("https://github.com/pallets/markupsafe/pull/469");
              inputRef.current?.focus();
            }}
          >
            Use example URL
          </button>
          <div className="pr-input-row">
            <input
              id="pr-url"
              ref={inputRef}
              type="url"
              required
              maxLength={300}
              placeholder="Paste a public PR URL"
              aria-describedby="pr-help"
              aria-invalid={invalidPR || undefined}
              value={prUrl}
              onChange={(event) => setPrUrl(event.target.value)}
              disabled={busy}
              spellCheck={false}
            />
            <button className="primary" type="submit" disabled={busy}>
              Analyze PR <Icon name="arrow" />
            </button>
          </div>
        </form>
        <div className="input-alternatives">
          {!onClose && demo}
          <div
            className="saved-report-entry"
            onDragOver={(event) => {
              event.preventDefault();
              event.dataTransfer.dropEffect = busy ? "none" : "copy";
            }}
            onDrop={(event) => {
              event.preventDefault();
              if (busy) return;
              const files = event.dataTransfer.files;
              if (files.length !== 1) {
                setDropError(true);
                return;
              }
              setDropError(false);
              onOpenSaved(files[0]);
            }}
          >
            <Icon name="file" />
            <div>
              <strong>Resume a review</strong>
              <p id="saved-file-help">
                Drop one exported report here or choose a file. Stays on this
                device · {maxReportMiB} MiB max.
              </p>
            </div>
            {dropError && <p role="alert">Drop one report at a time.</p>}
            {fileError && (
              <div
                className="saved-file-error"
                id="saved-file-error"
                role="alert"
              >
                <strong>Couldn’t open this report</strong>
                <p>{fileError}</p>
              </div>
            )}
            <button
              className="secondary"
              ref={savedButton}
              aria-describedby={
                fileError
                  ? "saved-file-error saved-file-help"
                  : "saved-file-help"
              }
              disabled={busy}
              onClick={() => savedInput.current?.click()}
            >
              Open saved report
            </button>
            <input
              className="visually-hidden"
              type="file"
              accept=".json,application/json"
              ref={savedInput}
              aria-label="Saved report JSON"
              tabIndex={-1}
              disabled={busy}
              onChange={(event) => {
                const file = event.target.files?.[0];
                if (file) {
                  setDropError(false);
                  onOpenSaved(file);
                }
                event.target.value = "";
              }}
            />
            {openingFile && <span role="status">Checking saved report…</span>}
          </div>
          <div>
            <Icon name="upload" />
            <div>
              <strong>Have a snapshot pair?</strong>
              <p>
                Send base.files and head.files JSON to the analysis service · 6
                MB max.
              </p>
            </div>
            <button
              ref={snapshotButtonRef}
              className="secondary"
              disabled={busy}
              onClick={() => fileInput.current?.click()}
            >
              Analyze snapshots
            </button>
            <input
              className="visually-hidden"
              ref={fileInput}
              aria-label="Upload snapshot JSON"
              type="file"
              accept=".json,application/json"
              disabled={busy}
              tabIndex={-1}
              onChange={(event) => {
                const file = event.target.files?.[0];
                if (file) onUpload(file);
                event.target.value = "";
              }}
            />
          </div>
          {onClose && demo}
        </div>
        <p className="input-footnote">
          <Icon name="shield" /> Static evidence guides review. Keep the full
          test suite as your merge gate.
        </p>
      </div>
    </section>
  );
}
