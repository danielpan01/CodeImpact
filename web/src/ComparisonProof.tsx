import { useState, type ReactNode } from "react";
import { EdgeEvidence } from "./Evidence";
import {
  atBudget,
  type Budget,
  type ComparisonDetail,
  type Side,
} from "./comparison";
import { reviewRevisions } from "./review-plan";
import { Icon } from "./Icon";

const revisions = ["base", "head"] as const;
const actionLabels = {
  add: "New recommendation",
  remove: "Withheld",
  upgrade: "Stronger evidence",
  retain: "Retained",
  diagnostic: "Source finding",
};
function location([file, start, end]: [string, number, number]) {
  return (
    <code>
      {file}:{start}
      {start !== end && "–" + end}
    </code>
  );
}

function Fold({
  label,
  children,
}: {
  label: string;
  children: () => ReactNode;
}) {
  const [expanded, setExpanded] = useState(false);
  return (
    <details onToggle={(e) => setExpanded(e.currentTarget.open)}>
      <summary>{label}</summary>
      {expanded && children()}
    </details>
  );
}

function SourceSites({ detail }: { detail: ComparisonDetail }) {
  const { operations, target, decision } = detail;
  const available = [
    ...new Set([
      ...Object.keys(operations.base),
      ...Object.keys(operations.head),
    ]),
  ];
  // A named operation can itself change between revisions (assignment → normalization).
  const primary = (rev: (typeof revisions)[number]) => {
    const sites = operations[rev];
    return (
      ["operation", "failure", "edit", "assign", "normalize", "loop"].find(
        (name) => Object.hasOwn(sites, name),
      ) ?? Object.keys(sites)[0]
    );
  };
  const first = { base: primary("base"), head: primary("head") };
  const semantic = !!decision && available.length > 0;
  const heading = [...new Set(Object.values(first).filter(Boolean))]
    .map((name) =>
      name === "unsupported_step"
        ? "First unsupported step"
        : name.replaceAll("_", " "),
    )
    .join(" → ");
  return (
    <>
      {semantic && (
        <div className="comparison-location">
          <b>
            <Icon name="code" /> {heading}
          </b>
          {revisions.map((rev) => (
            <div key={rev}>
              <span>{rev === "base" ? "Before" : "After"}</span>
              {first[rev]
                ? location(operations[rev][first[rev]])
                : "No site recorded"}
            </div>
          ))}
        </div>
      )}
      {target && (
        <div className="comparison-location">
          <b>
            <Icon name="file" /> Changed definition
          </b>
          {revisions.map((rev) => (
            <div key={rev}>
              <span>{rev === "base" ? "Before" : "After"}</span>
              {target[rev] ? location(target[rev]!) : "Absent"}
            </div>
          ))}
        </div>
      )}
      {revisions.map((rev) => {
        const entries = Object.entries(operations[rev])
          .filter(([name]) => !semantic || name !== first[rev])
          .sort(([a], [b]) => a.localeCompare(b, "en", { numeric: true }));
        if (!entries.length) return null;
        return (
          <Fold
            key={rev}
            label={`${rev === "base" ? "Base" : "Head"} operations · ${entries.length}`}
          >
            {() =>
              entries.map(([op, site]) => (
                <div className="comparison-site" key={op}>
                  <span>{op.replaceAll("_", " ")}</span>
                  {location(site)}
                </div>
              ))
            }
          </Fold>
        );
      })}
    </>
  );
}

export function ComparisonProof({
  side,
  engine,
  detail,
  budget,
}: {
  side: Side;
  engine: string;
  detail: ComparisonDetail;
  budget: Budget;
}) {
  const { rank, edges, exit_reason, missing_proof, withheld, decision } =
    detail;
  const witness = detail.witness ?? withheld;
  const mechanism =
    detail.lifecycle && decision?.kind === "closures"
      ? "returned callable"
      : decision?.kind.replaceAll("_", " ");
  const evidence = (
    <>
      {witness ? (
        <div className="comparison-witness">
          <b>
            {detail.lifecycle && !withheld
              ? "Dependency summary"
              : witness.reason}
          </b>
          {detail.lifecycle && !withheld && (
            <p>
              The graph may condense multiple lifecycle steps into one
              dependency.
            </p>
          )}
          <p>
            {reviewRevisions[witness.path_revision]} · Heuristic {witness.score}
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
        </div>
      ) : (
        rank === null && <p>No recommendation</p>
      )}
      {exit_reason && <p>{exit_reason}</p>}
      {missing_proof && <p>{missing_proof}</p>}
      {detail.lifecycle ? (
        <Fold label="Operation and definition ranges">
          {() => <SourceSites detail={detail} />}
        </Fold>
      ) : (
        <SourceSites detail={detail} />
      )}
      {edges.length > 0 && (
        <Fold label="Source locations">
          {() =>
            edges.map((edge, i) => (
              <div className="comparison-edge" key={edge.id}>
                <b>
                  Step {i + 1} → {i + 2}
                </b>
                <EdgeEvidence edge={edge} defer />
              </div>
            ))
          }
        </Fold>
      )}
    </>
  );
  return (
    <section className={"comparison-proof " + side}>
      <h4>
        <span>
          {side === "reference" ? "Reference" : "Candidate"}{" "}
          <code>{engine}</code>
        </span>
        {rank !== null && (
          <span>
            Rank {rank}
            {!atBudget(rank, budget) && " · Outside budget"}
          </span>
        )}
      </h4>
      {detail.unavailable && (
        <p className="comparison-limitation">
          <b>Historical witness unavailable</b>
          Only this engine’s recorded order is available for this case.
        </p>
      )}
      {decision && (
        <p className="comparison-decision">
          <b>
            {detail.inherited
              ? "Inherited framework assumption"
              : decision.kind === "restored"
                ? "Conservative fallback"
                : decision.action === "retain" && rank === null
                  ? "No change"
                  : actionLabels[decision.action]}{" "}
            · {mechanism}
          </b>
          {decision.reason}
        </p>
      )}
      {withheld && (
        <p className="comparison-limitation">
          <b>Withheld evidence</b>
          The earlier path is shown for review. It carries no rank in this
          engine.
        </p>
      )}
      {detail.lifecycle ? (
        <Fold label="Dependency and source ranges">{() => evidence}</Fold>
      ) : (
        evidence
      )}
    </section>
  );
}
