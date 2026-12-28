import { useState } from "react";
import controls from "./meridian-controls.json" with { type: "json" };
import "./meridian.css";

type Control = keyof typeof controls;
const explanations: Record<Control, [string, string]> = {
  cached_path: [
    "Cached path",
    "An assignment redirects the cached path. Reading it could reveal the changed source.",
  ],
  companion: [
    "New companion name",
    "The attribute write first looks up the companion. Adding that name can change whether the lookup raises.",
  ],
  metaclass: [
    "Metaclass descriptor",
    "The descriptor on type takes precedence over the class member. The member cannot justify the proposed call.",
  ],
  instance: [
    "Instance field",
    "TestCase initializes a field under this name. Instance lookup can select that field before the method.",
  ],
  script_import: [
    "Local module",
    "The script directory can supply its own argparse. The standard library parser is no longer established.",
  ],
};
export function MeridianSafety() {
  const [key, setKey] = useState<Control>("cached_path");
  const row = controls[key];
  return (
    <section aria-label="Ownership checks" className="meridian-checks">
      <details className="horizon-questions">
        <summary>Why a claim was rejected · Five authored controls</summary>
        <label>
          Competing owners
          <select
            value={key}
            onChange={(e) => setKey(e.target.value as Control)}
          >
            {(Object.keys(explanations) as Control[]).map((id) => (
              <option key={id} value={id}>
                {explanations[id][0]}
              </option>
            ))}
          </select>
        </label>
        <div role="status">
          <p>
            <b>{row.selected ? "Fallback restored" : "Claim rejected"}</b> · The
            Prism result included {row.selected ? "a withdrawal" : "a recovery"}{" "}
            ({row.kind}). {explanations[key][1]}
          </p>
          <p>
            <code>{row.test}</code>
          </p>
          {row.witness && (
            <p>
              {row.witness.reason} · {row.witness.evidence_path.join(" → ")}
            </p>
          )}
        </div>
        <div className="meridian-facts">
          {(["base", "head"] as const).map((rev) => (
            <div key={rev}>
              <h3>{rev === "head" ? "Head" : "Base"}</h3>
              {row.facts[rev].map((e, i) => (
                <p key={i}>
                  {e.role} · {e.name} · {e.path}:{e.site[0]}
                  <br />
                  <code>{e.code}</code>
                </p>
              ))}
            </div>
          ))}
        </div>
        <p>
          These are local safety checks. They contribute no measured study
          results. Reproduce with <code>make review-meridian</code>.
        </p>
      </details>
    </section>
  );
}
