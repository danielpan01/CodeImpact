"""Retrospective review of the *previous* 28 projects. Never imported by selection.

The panel's original labels and notes stay intact. Supplement them with
bilateral alternative graph closures, an explicit competing observation
and the reason a proposed withdrawal is admissible under the ordinary runner.
"""

import argparse
import hashlib
import json
import warnings
from collections import Counter

from codeimpact.models import AnalysisRequest
from codeimpact.real_evaluate import require
from scripts import (
    atlas_inputs,
    horizon_engine,
    meridian_cut,
    meridian_cut_check,
    prism_guard,
    prism_inputs,
    prism_screen,
)
from scripts.scope_study import ROOT

HISTORY = ROOT / "datasets/prism-v1"
DATA = ROOT / "datasets/meridian-v1/extras.json"
PIN = "cc5fd3fb145ca7633aa96f4172c472dd51239782fd382a87f377f4ee68001cad"

# Post-observation notes, never decision conditions. Paths and ranges below
# describe other observations in addition to the draft's focal operation.
NOTES = {
    "008": (
        "numeric rejection",
        "On an unsupported platform the initial OSError ends the call earlier. On Windows the "
        "integer conversion precedes the strict bound. The added directory test has no eager "
        "header.",
        "File recreation and timestamp equality before the invocation are unverified.",
        [
            ("win32_setctime.py", [3, 36], [3, 36]),
            ("win32_setctime.py", [45, 52], [45, 52]),
            ("tests/test_setctime.py", None, [22, 27]),
            ("tests/test_setctime.py", [137, 147], [146, 156]),
        ],
    ),
    "068": (
        "registration",
        "Reading initial metadata bypasses conversion only if extension setup does not drive "
        "the registered preprocessor.",
        "Markdown delivery and the new parametrized companion need independent collection proofs.",
        [
            ("full_yaml_metadata.py", [20, 27], [20, 27]),
            ("full_yaml_metadata.py", [41, 57], [41, 57]),
            ("tests/test_metadata_parsing.py", None, [150, 177]),
        ],
    ),
    "071": (
        "receiver rejection",
        "The shared search object constructs a query with two characters. Its length guard "
        "raises before either URL. A second test also changes its link assertion.",
        "Both Git trees list libgen_api/setup.cfg but neither includes its bytes in the "
        "runner capture. The global receiver and separate assertion are additional obstacles.",
        [
            ("libgen_api/libgen_search.py", [9, 11], [9, 11]),
            ("libgen_api/search_request.py", [34, 39], [34, 39]),
            ("libgen_api/search_request.py", [49, 55], [49, 55]),
            ("test/test_pytest.py", [77, 85], [77, 85]),
        ],
    ),
    "165": (
        "companion import",
        "The helper does not need a lazy lookup. Other changed operations include hook "
        "registration, cache eviction and generated destructor lookup.",
        "The companion adds an eager import. Reflection, data-file reads and delayed "
        "destruction remain outside the closed observation grammar.",
        [
            ("utlz/tests/test_utlz.py", None, [1, 1]),
            ("utlz/tests/test_utlz.py", [174, 206], [175, 230]),
            ("utlz/__init__.py", [467, 504], [467, 504]),
            ("utlz/__init__.py", [534, 535], [534, 536]),
        ],
    ),
    "166": (
        "operator dispatch",
        "Construction eagerly stores bound operators. Invocation depends on token order. A "
        "failing dispatch can evaluate the changed handler even when neither edited operator "
        "was requested.",
        "No closed dispatch, exception and collection proof. A separate test-shaped module "
        "unconditionally calls its helper at import, so launcher discovery also matters.",
        [
            ("pyrpn/rpn.py", [32, 39], [32, 39]),
            ("pyrpn/rpn.py", [56, 59], [56, 61]),
            ("pyrpn/rpn.py", [73, 75], [75, 79]),
            ("pyrpn/rpn.py", [90, 118], [94, 122]),
            ("tests/testing/test.py", [5, 28], [5, 28]),
        ],
    ),
    "257": (
        "recursive type dispatch",
        "An earlier type branch can bypass both state and partial handling. Nested encodes, "
        "decode tag ordering and re-encoding are distinct routes.",
        "The changed serializer and decoder require a closed recursive input and tag proof. "
        "Package wildcard publication and collection-time shelf setup are outside this slice.",
        [
            ("binfootprint/__init__.py", [1, 2], [1, 2]),
            ("binfootprint/binfootprint.py", [418, 449], [418, 449]),
            ("binfootprint/binfootprint.py", [452, 483], [452, 483]),
            ("tests/test_shelve_cache.py", [25, 31], [25, 31]),
        ],
    ),
    "270": (
        "external input",
        "Both formulas can sum syllables, but a changed indexed lookup needs a word of length "
        "at least two.",
        "No authenticated text and tokenizer outcome establishes the word or its length.",
        [
            ("tests/test_readability.py", [12, 20], [12, 20]),
            ("text_explore/counts.py", [174, 175], [177, 178]),
        ],
    ),
    "277": (
        "forwarded default",
        "Four calls omit a discriminator. Both possible assignments forward its unchanged "
        "default. A sibling explicitly requests the changed branch.",
        "A typed or ambiguous argument, alternate call, changed import or additional observer "
        "would prevent isolation.",
        [
            ("jsoncli/__init__.py", [19, 44], [19, 44]),
            ("jsoncli/__init__.py", [81, 95], [81, 102]),
            ("tests/test_jsoncli.py", [55, 68], [55, 68]),
        ],
    ),
    "278": (
        "nested discovery",
        "A surrounding test calls the cache wrapper on hit or miss. Signature generation runs "
        "before lookup. The added companion installs a custom generator.",
        "The nested ID lacks an independent runner entry. A wrapper call by its owner does "
        "not settle that definition's impact.",
        [
            ("redis_cache/redis_cache.py", [16, 18], [16, 30]),
            ("tests/test_redis_cache.py", None, [129, 155]),
        ],
    ),
    "299": (
        "decorator state",
        "The fixture creates a decorated receiver. Formatting requires dry mode. The "
        "alternative returns through the original function.",
        "The fixture, shared class state and eager wrapper installation need separate proofs. "
        "Setup and example modules also change.",
        [("dryable/__init__.py", [14, 35], [14, 35]), ("test/test_dryable.py", [4, 23], [4, 23])],
    ),
    "306": (
        "field dispatch",
        "Encoding and primitive timestamp parsing bypass both object field loops. Test import "
        "and class registration are separate effects.",
        "The new import, package version and inherited field metadata are outside verified "
        "startup and receiver isolation.",
        [
            ("nvelope/__init__.py", [1, 1], [1, 1]),
            ("nvelope/nvelope.py", [94, 120], [94, 120]),
            ("nvelope/nvelope.py", [159, 188], [159, 188]),
            ("tests/test_nvelope.py", None, [20, 20]),
            ("tests/test_nvelope.py", None, [350, 375]),
        ],
    ),
    "310": (
        "launcher isolation",
        "Requirement and version parsers run independently of the setup callable. These tests "
        "request no process launcher fixture.",
        "Shared initialization, parser effects and project configuration remain open. The "
        "separate temporary launcher is a possible observer only for other fixture consumers.",
        [
            ("parcyl.py", [186, 197], [186, 196]),
            ("parcyl.py", [319, 338], [318, 337]),
            ("parcyl.py", [565, 586], [564, 585]),
            ("tests/conftest.py", [9, 56], [9, 56]),
        ],
    ),
    "320": (
        "decorated branch",
        "Neither supplied event enables warm-up under the default flag. Logging, client "
        "selection and a shared-state write precede fan-out.",
        "Setup-created fakes and decorator captures are not independently closed. The "
        "invocation payload and error logger are both changed effects.",
        [
            ("tests/test_warmer.py", [8, 45], [8, 45]),
            ("lambdawarmer/__init__.py", [20, 51], [20, 51]),
            ("lambdawarmer/__init__.py", [97, 114], [97, 122]),
        ],
    ),
}

# Inputs that have a shared original rationale but different observable work.
DETAILS = {
    "test_flat_list": "List flattening only.",
    "test_flo": "Formatting caller locals involves frame access.",
    "test_func_has_arg": "Argument introspection on local definitions.",
    "test_load_json": "A JSON fixture is read.",
    "test_text_with_newlines": "Wrap a string.",
    "test_write_json": "Read and write a temporary file.",
    "test_repr": "Construct and render. No explicit solve.",
    "test_rpn_const_pi": "One constant, no dispatch loop.",
    "test_rpn_func1": "Addition, multiplication and sine.",
    "test_rpn_simple1": "Addition.",
    "test_rpn_simple2": "Addition and multiplication.",
    "test_rpn_solve_str": "The classmethod delegates a cosine expression.",
    "test_abc_parameter": "Explicit key protocol and component values.",
    "test_atom": "Scalars, special values and byte strings.",
    "test_complex": "The dedicated complex tag.",
    "test_dict": "Scalar keys and values.",
    "test_list": "Lists containing a tuple and array.",
    "test_named_tuple": "Named fields with scalar values.",
    "test_nparray": "Numeric arrays and a tuple containing arrays.",
    "test_tuple": "Nested tuples.",
    "test_version_tag": "Integer encoding and a version read, no decoding.",
    "test_Req_markereval": "Parse and evaluate markers.",
    "test_Req_parse": "Parse requirements.",
    "test_parseVersion": "Normalize versions.",
    "test_parseVersionInvalid": "Exercise invalid version rejection.",
    "test_asdict_fix": "Nested object serialization.",
    "test_mapping_conv": "Mapping serialization.",
    "test_obj_to_json": "Object construction and encoding.",
    "test_cache_hit.test_function": "Outer wrapper call on line 122.",
    "test_cache_miss.test_function": "Outer wrapper call on line 33.",
    "test_cache_miss_expiration.test_function": "Outer wrapper call on line 95.",
    "test_cache_miss_kwargs.test_function": "Outer wrapper call on line 64.",
}


def _runner(pair, raw):
    try:
        prism_guard.runner(pair, raw["review_data"], raw["revisions"])
    except ValueError:
        return False
    return True


def _read(case, source, annotations):
    raw = (HISTORY / "screen" / (case + ".json")).read_bytes()
    capture = json.loads(raw)
    pair = atlas_inputs.source_identity(
        (
            case,
            None,
            AnalysisRequest.model_validate({"label": case, **capture["inputs"]}),
            annotations["labels"],
            None,
        ),
        source,
        False,
    )
    old, tests, _, args = prism_inputs.inputs(source["reference"], {"capture": capture})
    args.pop("previous")
    order = source["orders"]["combined"]
    unchanged = [s for s in order if s not in source["direct"]]
    candidates = meridian_cut.infer(pair, old, tests, set(order), **args)
    for sid, claim in candidates.items():
        meridian_cut_check.verify(pair, old, sid, claim, **args)
    # Only after analysis join observations to the original draft.
    short = case[-3:]
    retained = [s for s in unchanged if s not in candidates]
    records = {}
    for sid in unchanged:
        draft = annotations["labels"][sid]
        require(source["labels"][sid] == draft["label"] and not draft["direct_edit"], "Draft drift")
        if draft["label"] == "affected":
            require(sid in retained, "Protected loss")
            continue
        mechanism, other, blocker, ranges = NOTES[short]
        path = old.witnesses[sid]
        closure = horizon_engine.closure(old, sid)
        kind = path["kind"]
        if kind == "conservative":
            kind = (
                "test module"
                if path["evidence_path"][-1].split("::")[0] == sid.split("::")[0]
                else "production module"
            )
        require(
            kind in {"resolved", "production module", "test module"}
            and (sid not in candidates or draft["label"] == "unaffected"),
            "Unprotected pick",
        )
        records[sid] = dict(
            label=draft["label"],
            spans=draft["spans"],
            rank=dict(
                whole=order.index(sid) + 1,
                unchanged=unchanged.index(sid) + 1,
                guard_only_unchanged=retained.index(sid) + 1 if sid in retained else None,
            ),
            category=kind,
            witness=path,
            alternatives=closure,
            draft_rationale=draft["rationale"],
            observable=next(
                (v for k, v in DETAILS.items() if sid.endswith(("." + k, "::" + k))),
                draft["rationale"],
            ),
            first_unresolved=blocker if sid in retained else None,
            decision=candidates.get(sid, "retain"),
        )
    if not records:
        return None
    grouped = set()
    for record in records.values():
        for effect in record["alternatives"].values():
            grouped.update(effect["edges"])
    for filename, a, b in ranges:
        for side, location in (("base", a), ("head", b)):
            if location:
                require(
                    1
                    <= location[0]
                    <= location[1]
                    <= len(capture["inputs"][side]["files"][filename].splitlines()),
                    "Bad secondary range for " + case + " " + filename,
                )
    return dict(
        repository=source["repository"],
        capture_sha256=hashlib.sha256(raw).hexdigest(),
        source_sha256={k: v["receipt"]["source_sha256"] for k, v in capture["revisions"].items()},
        change_url=capture["change_url"],
        cohort=source["population"],
        revision={k: v["receipt"]["commit"]["sha"] for k, v in capture["revisions"].items()},
        runner_inputs_authenticated=_runner(pair, capture),
        mechanism=mechanism,
        competing_observation=other,
        supporting_ranges=ranges,
        edges={k: old.edges[k] for k in sorted(grouped)},
        primary_operation=annotations["operation"],
        edits=source["changes"],
        records=records,
    )


def build():
    prism_screen.sealed_files()
    first = (HISTORY / "fresh-first.json").read_bytes()
    require(hashlib.sha256(first).hexdigest() == PIN, "Changed Prism observation")
    projects = json.loads(first)["cases"]
    notes = json.loads((HISTORY / "screen/annotations.json").read_bytes())["cases"]
    require(projects.keys() == notes.keys() and len(notes) == 28, "Incomplete panel")
    cases = {}
    counts = Counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        for case, source in sorted(projects.items()):
            group = _read(case, source, notes[case])
            if group:
                cases[case] = group
                for row in group["records"].values():
                    counts[row["label"] + " / " + row["category"]] += 1
    require(set(cases) == {"prism_" + n for n in NOTES}, "Missing observations")
    require(
        counts
        == {
            "unaffected / resolved": 17,
            "unaffected / test module": 11,
            "unaffected / production module": 10,
            "uncertain / resolved": 3,
            "uncertain / test module": 4,
        },
        "Incomplete error inventory",
    )
    return json.loads(
        json.dumps(
            dict(
                schema="meridian-guard-audit-v1",
                original_sha256=PIN,
                review=(
                    "Post-observation Codex review of unchanged Prism agent draft A. "
                    "No human adjudication."
                ),
                counts=counts,
                cases=cases,
            )
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = build()
    if args.check:
        require(json.loads(DATA.read_bytes()) == result, "Guard inventory drift")
        print(json.dumps(result["counts"], sort_keys=True))
    else:
        print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
