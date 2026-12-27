import {
  decisionAt,
  type ReviewStatus,
  type ReviewDecisions,
} from "./review-plan";
import type { Recommendation } from "./types";

export const categories = {
  resolved: "Resolved calls",
  fixture: "Fixture dependencies",
  conservative: "Conservative fallback",
  changed: "Test changed",
  other: "Other explanation",
} as const;
export type Category = keyof typeof categories;
export const reviewLimits = ["1", "3", "5", "10"] as const;
export type TestControls = {
  trails?: boolean;
  plan?: "" | ReviewStatus;
  dependency?: string;
  file?: string;
  gap?: "" | "mixed" | "conservative" | "fixture" | "single";
  group?: "" | "file" | "target";
  limit: "all" | (typeof reviewLimits)[number];
  query: string;
  category: "all" | Category;
  sort: "analysis" | "name" | "file" | "priority";
};
export const defaultTestControls: TestControls = {
  limit: "all",
  query: "",
  category: "all",
  sort: "analysis",
};

export function targetName(recommendation: Recommendation) {
  const [file, name] = recommendation.evidence_path.at(-1)!.split("::");
  return name === "<module>" ? file : name;
}

export function explanationCategory(reason: string): Category {
  switch (reason) {
    case "Resolved call path":
      return "resolved";
    case "Resolved fixture dependency":
      return "fixture";
    case "Conservative module/import dependency":
      return "conservative";
    case "Test itself changed":
      return "changed";
    default:
      return "other";
  }
}

// Code-point ordering and a stable symbol tie-breaker are locale independent.
const compare = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

export function rankedPool(
  recommendations: Recommendation[],
  limit: TestControls["limit"],
) {
  // Searching or sorting within the first K must never promote a
  // lower-ranked result into the original analysis budget.
  return limit === "all"
    ? recommendations
    : recommendations.slice(0, Number(limit));
}

export function reviewTests(
  recommendations: Recommendation[],
  controls: TestControls,
  decisions: ReviewDecisions = {},
) {
  const terms = controls.query
    .trim()
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean);
  const result = rankedPool(recommendations, controls.limit).filter(
    (r, index) =>
      (!controls.plan || decisionAt(decisions, index) === controls.plan) &&
      (!controls.file ||
        r.evidence_path.at(-1)?.split("::")[0] === controls.file) &&
      (!controls.dependency ||
        r.evidence_path.some((id) =>
          id.toLowerCase().includes(controls.dependency!.trim().toLowerCase()),
        )) &&
      (!controls.gap ||
        (controls.gap === "mixed"
          ? r.path_revision === "mixed"
          : controls.gap === "single"
            ? ["before", "after"].includes(r.path_revision)
            : explanationCategory(r.reason) === controls.gap)) &&
      (controls.category === "all" ||
        explanationCategory(r.reason) === controls.category) &&
      terms.every((term) => r.symbol.toLowerCase().includes(term)),
  );
  if (controls.sort !== "analysis")
    result.sort((a, b) => {
      const order =
        controls.sort === "priority"
          ? a.score - b.score
          : controls.sort === "name"
            ? compare(
                a.symbol.split("::")[1] ?? a.symbol,
                b.symbol.split("::")[1] ?? b.symbol,
              )
            : compare(a.symbol.split("::")[0], b.symbol.split("::")[0]);
      return order || compare(a.symbol, b.symbol);
    });
  if (controls.group)
    result.sort((a, b) =>
      compare(groupName(a, controls.group), groupName(b, controls.group)),
    );
  return result;
}

export const groupName = (r: Recommendation, group: TestControls["group"]) =>
  group === "file"
    ? r.symbol.split("::")[0]
    : group === "target"
      ? r.evidence_path.at(-1)!
      : "";
