"""Retrospective triage only. Never imported from inference."""

from collections import defaultdict, deque

from scripts.audit_semantic_flow import projects

DISPUTE = "tests/test_iterable.py::IterableTests.test_match_iterable_with_tuples"

# Source review notes keyed by development capture. These are obligations to test,
# not conclusions about reachability. No analysis engine reads this table.
ROUTES = {
    "sem_head": (
        "lifecycle|binding|argument branch",
        "Trace setup. Verify sentinel identity and position, including indirect calls.",
    ),
    "sem_bookmarks": (
        "receiver|argument branch",
        "Distinguish wrapper equality from node hashing. Close membership, CLI and file branches.",
    ),
    "sem_binary": (
        "receiver|dynamic operation",
        "Resolve the allocating descriptor's exact annotated dataclass field.",
    ),
    "sem_collection": (
        "framework delivery|fixture return|callback",
        "Resolve the nested request and options. Controller delivery needs a contract.",
    ),
    "sem_cron": (
        "input|argument branch|binding",
        "Resolve the checker import, system mode and complete row before minute validation.",
    ),
    "sem_expand": (
        "external prerequisite|dynamic operation",
        "Terminal event delivery and prompt scheduling lack a bounded contract.",
    ),
    "sem_merchant": (
        "fixture discovery|constructor|inheritance",
        "Follow the local fixture to the inherited constructor and its nested checker.",
    ),
    "sem_schema": (
        "lifecycle|input|constructor",
        "Establish setup, document input and generator completion before component assembly.",
    ),
    "sem_keys": (
        "inheritance|exception",
        "Trace the inherited assertion through integer conversion failure to attribute access.",
    ),
    "sem_parser": (
        "fixture return|inheritance|argument branch",
        "Bind the supplied query object and show entry into a nonempty relation loop.",
    ),
    "batch_factory": (
        "initialization|registration",
        "The shared front-inserting parser registry and companion test collection remain open.",
    ),
    "scope_color": (
        "initialization|registration|receiver",
        "Default formatter selection leaves logging handlers, registration and fixture state open.",
    ),
}


def alternatives(case, tests):
    """Evidence closure for triage only. Never join different sides into a path."""
    result = {s: {} for s in tests}
    changed = {v["symbol"] for v in case["changes"]}
    for i, side in enumerate(("base", "head"), start=3):
        adjacency = defaultdict(list)
        for key, edge in sorted(case["edges"].items()):
            if edge[i]:
                adjacency[edge[0]].append((key, edge[2]))
        for s in result:
            seen, edges = {s}, []
            pending = deque([s])
            incomplete = False
            while pending and not incomplete:
                for key, dest in adjacency[pending.popleft()]:
                    if len(edges) >= 512 or len(seen) >= 256:
                        incomplete = True
                        break
                    edges.append(key)
                    if dest not in seen:
                        pending.append(dest)
                        seen.add(dest)
            result[s][side] = dict(
                targets=sorted(seen & changed),
                edges=sorted(edges),
                incomplete=incomplete,
            )
    return result


def inventory(cases, successor=None):
    result = {}
    groups = defaultdict(set)
    for cid, c in projects(cases).items():
        rows = {}
        order = c["orders"]["combined"]
        after = successor[cid] if successor else None
        rankings = {name: {s: i for i, s in enumerate(seq, 1)} for name, seq in c["orders"].items()}
        if after:
            rankings["successor"] = {s: i for i, s in enumerate(after["orders"]["combined"], 1)}
        labels = c["labels"]
        cuts = defaultdict(list)
        for pool in ("whole_head", "unchanged"):
            selected = [s for s in order if pool == "whole_head" or s not in c["direct"]]
            for k in (1, 3, 5, 10):
                if any(labels[s] == "affected" for s in selected[k:]) and any(
                    labels[s] != "affected" for s in selected[:k]
                ):
                    for s in selected:
                        if (labels[s] == "affected") != (s in selected[:k]):
                            cuts[s].append([pool, k])
        for s, label in labels.items():
            selected = s in order
            issue = (
                "miss"
                if label == "affected" and not selected
                else "false positive"
                if label == "unaffected" and selected
                else label
                if selected and label in ("uncertain", "unclassified")
                else "budget"
                if cuts[s]
                else None
            )
            if not issue:
                continue
            w = c["witnesses"].get(s)
            tags = set()
            note = c["semantic"].get(s, {}).get("reason")
            if issue == "miss":
                tags.add("missing dependency")
            if cuts[s]:
                tags.add("ranking")
            if issue in ("uncertain", "unclassified") or s == DISPUTE:
                tags.add("label ambiguity")
            if w and w["kind"] == "conservative":
                tags.add("module fallback")
            elif issue == "false positive":
                tags.add("incomplete evidence")
            if cid in ROUTES and issue != "budget":
                roles, note = ROUTES[cid]
                tags.update(roles.split("|"))
            if note and "limit" in note.lower():
                tags.add("resource limit")
            if s == DISPUTE:
                note = "Dynamic enumeration may invoke sentinel tests. Keep for review."
            if not note:
                note = "Unknown branch. Audit initialization and all independent paths."
            decision = after["lifecycle"].get(s) if after else None
            reason = decision.get("reason", "") if decision else ""
            if "limit" in reason.lower() or "budget" in reason.lower():
                tags.add("resource limit")
            if "ambiguous" in reason.lower() or "shadow" in reason.lower():
                tags.add("binding")
            if decision and decision.get("kind") == "driver" and decision.get("after"):
                route = decision["after"].get("route")
                tags.add("driver/" + str(route))
            for tag in tags:
                groups[tag].add((c["repository"], cid, s))
            rows[s] = dict(
                issue=issue,
                selected=selected,
                direct=s in c["direct"],
                label=label,
                ranks={name: r.get(s) for name, r in rankings.items()},
                witness=w,
                score=w.get("score") if w else None,
                fallback=w.get("reason") if w and w["kind"] == "conservative" else None,
                framework=decision.get("contract") if decision else None,
                first_missing_dependency=(
                    decision["before"]["target"]
                    if issue == "miss" and decision and decision["action"] == "add"
                    else None
                ),
                dependencies=sorted(k for k, v in c["edges"].items() if v[0] == s),
                budget=cuts[s],
                mechanisms=sorted(tags),
                obligation=note,
                decision=decision,
                first_blocker=reason if decision and decision["action"] == "retain" else None,
                candidate_witness=after["witnesses"].get(s) if after else None,
                review="source judgment inherited",
                new_independent_adjudication=False,
            )
        result[cid] = dict(
            repository=c["repository"],
            revisions=c["revisions"],
            changes=c["changes"],
            edges=c["edges"] if rows else {},
            alternatives=alternatives(c, rows),
            operation=c.get("operation"),
            rows=rows,
        )
    return dict(
        cases=result,
        total=sum(len(c["rows"]) for c in result.values()),
        review="Inherited judgments, no new independent adjudication",
        distinct_project_test_ids={k: len({(r[0], r[2]) for r in v}) for k, v in groups.items()},
        counts={
            k: dict(tests=len(v), cases=len({r[1] for r in v}), repositories=len({r[0] for r in v}))
            for k, v in groups.items()
        },
    )
